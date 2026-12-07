"""
Shared Spark 4 session bootstrap for CSC-483/683.

Import this instead of hand-rolling a SparkSession in every notebook:

    from spark_setup import start_spark
    spark = start_spark("MyDemo", delta=True)

Why this file exists (each of these cost a lab session to discover):

1. PYSPARK_PYTHON.  Spark launches its Python workers with whatever `python3`
   it finds, not the interpreter running the notebook.  If a different Python
   is first on PATH (a conda base env, a system Python), the worker crashes
   with `TypeError: unsupported operand type(s) for |: 'type' and 'type'`,
   because PySpark 4 uses `X | Y` type syntax that needs Python >= 3.10.
   We pin the workers to sys.executable.

2. JAVA_HOME.  Spark 4 needs Java 17 or 21; Java 8 and 11 are gone.  We look
   in the conda environment first, so a student who created the env from
   environment_spark4.yml needs no separate JDK install.

3. delta + graphframes together.  configure_spark_with_delta_pip() *replaces*
   spark.jars.packages, so setting it yourself silently loses the GraphFrames
   jar and you get ClassNotFoundException on org.graphframes.GraphFramePythonAPI.
   Extra coordinates must go through its extra_packages argument.

4. ANSI mode.  Spark 4 turns spark.sql.ansi.enabled on by default, so a bad
   cast raises instead of returning NULL.  That is the better default and we
   teach it, but pass ansi=False to run a Spark 3-era notebook unchanged.

5. Jars are launch-time only.  py4j starts one JVM per process, and
   spark.jars.packages is read when that JVM launches.  So if you run a plain
   start_spark() first and only later ask for delta=True, the jars are never
   added and you get [DATA_SOURCE_NOT_FOUND] delta -- calling spark.stop() in
   between does not help.  Declare delta/graphframes on the FIRST session the
   kernel creates, or restart the kernel.
"""

from __future__ import annotations

import os
import platform
import subprocess
import sys
import warnings

# GraphFrames moved to the io.graphframes group id in 0.10.0 and publishes a
# separate artifact per Spark major version.  The Scala classes inside the jar
# are still org.graphframes.*, which is why the group id alone looks wrong.
GRAPHFRAMES_SPARK4 = "io.graphframes:graphframes-spark4_2.13:0.12.2"
GRAPHFRAMES_SPARK3 = "io.graphframes:graphframes-spark3_2.12:0.12.2"

SUPPORTED_JDKS = (17, 21)


def _find_java_home() -> str | None:
    """Return a JAVA_HOME for a JDK Spark 4 accepts, or None."""
    # The environment's OWN jdk wins over an inherited JAVA_HOME.  environment
    # _spark4.yml ships a matching JDK, and on Apple Silicon that one is arm64
    # while a JAVA_HOME inherited from the shell is often an x86_64 build that
    # runs under Rosetta -- same Spark, markedly slower, for no reason.
    prefix = os.environ.get("CONDA_PREFIX")
    if prefix:
        for candidate in (
            os.path.join(prefix, "lib", "jvm"),
            os.path.join(prefix, "Library", "lib", "jvm"),
        ):
            if os.path.isdir(candidate):
                return candidate

    if os.environ.get("JAVA_HOME"):
        return os.environ["JAVA_HOME"]

    prefix = os.environ.get("CONDA_PREFIX")
    if prefix:
        for candidate in (
            os.path.join(prefix, "lib", "jvm"),            # linux / macOS
            os.path.join(prefix, "Library", "lib", "jvm"),  # windows
        ):
            if os.path.isdir(candidate):
                return candidate

    if sys.platform == "darwin":
        for major in SUPPORTED_JDKS:
            try:
                out = subprocess.run(
                    ["/usr/libexec/java_home", "-v", str(major)],
                    capture_output=True, text=True, timeout=20,
                )
                if out.returncode == 0 and out.stdout.strip():
                    return out.stdout.strip()
            except (OSError, subprocess.SubprocessError):
                pass
    return None


def _java_major(java_home: str) -> int | None:
    exe = os.path.join(java_home, "bin", "java")
    if not os.path.exists(exe) and os.path.exists(exe + ".exe"):
        exe += ".exe"
    try:
        out = subprocess.run([exe, "-version"], capture_output=True, text=True, timeout=30)
    except (OSError, subprocess.SubprocessError):
        return None
    # `java -version` writes to stderr: 'openjdk version "17.0.2" 2022-01-18'
    text = (out.stderr or "") + (out.stdout or "")
    for token in text.replace('"', " ").split():
        head = token.split(".")[0]
        if head.isdigit():
            return int(head)
    return None


def _warn_if_rosetta(java_home: str) -> None:
    """An x86_64 JDK on Apple Silicon runs under Rosetta and is markedly slower."""
    if sys.platform != "darwin" or platform.machine() != "arm64":
        return
    exe = os.path.join(java_home, "bin", "java")
    try:
        out = subprocess.run(["file", "-b", exe], capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return
    if "x86_64" in out.stdout and "arm64" not in out.stdout:
        warnings.warn(
            "The JDK at %s is an x86_64 build running under Rosetta on Apple "
            "Silicon; Spark jobs will be noticeably slower. Install a native "
            "arm64 JDK 17 (the conda env already ships one: "
            "conda install -c conda-forge openjdk=17)." % java_home,
            RuntimeWarning, stacklevel=3,
        )


def start_spark(
    app_name: str = "CSC483",
    *,
    delta: bool = False,
    graphframes: bool = False,
    ansi: bool = True,
    master: str = "local[*]",
    shuffle_partitions: int = 8,
    driver_memory: str | None = None,
    extra_conf: dict[str, object] | None = None,
    extra_packages: list[str] | None = None,
    quiet: bool = True,
    banner: bool = True,
):
    """Build and return a SparkSession configured for this course.

    delta        add the Delta Lake catalog/extension and resolve delta-spark's jars
    graphframes  add the GraphFrames jar matching the installed Spark major version
    ansi         leave Spark 4's ANSI SQL mode on (default) or fall back to Spark 3 behaviour
    """
    # 1. Workers must use *this* interpreter, before pyspark is imported.
    os.environ.setdefault("PYSPARK_PYTHON", sys.executable)
    os.environ.setdefault("PYSPARK_DRIVER_PYTHON", sys.executable)

    # 2. A JDK Spark 4 accepts.
    java_home = _find_java_home()
    if java_home:
        os.environ["JAVA_HOME"] = java_home
        major = _java_major(java_home)
        if major is not None and major not in SUPPORTED_JDKS:
            warnings.warn(
                "JAVA_HOME points at Java %s. Spark 4 supports Java %s; Java 8 "
                "and 11 were dropped." % (major, " or ".join(map(str, SUPPORTED_JDKS))),
                RuntimeWarning, stacklevel=2,
            )
        _warn_if_rosetta(java_home)
    else:
        warnings.warn(
            "No JAVA_HOME found. Install a JDK 17 (conda install -c conda-forge "
            "openjdk=17) or set JAVA_HOME yourself.", RuntimeWarning, stacklevel=2,
        )

    import pyspark
    from pyspark.sql import SparkSession

    # A stale kernel is the single most confusing failure in this course: the
    # environment is upgraded while a kernel stays open, so the kernel runs the
    # old pyspark from memory against jars that no longer exist on disk. The
    # symptoms appear far from the cause (ConnectionRefusedError, a missing
    # *.jar, tracebacks whose source does not match the line number), so check
    # it here and say exactly what to do.
    if int(pyspark.__version__.split(".")[0]) < 4:
        raise RuntimeError(
            f"This kernel has PySpark {pyspark.__version__} loaded, but these "
            f"notebooks need 4.x.\n  interpreter: {sys.executable}\n"
            "Fix: Kernel -> Restart Kernel, then Kernel -> Change Kernel -> "
            "'Python (csc483-spark4)'."
        )

    spark_major = int(pyspark.__version__.split(".")[0])

    builder = (
        SparkSession.builder.appName(app_name)
        .master(master)
        .config("spark.sql.shuffle.partitions", str(shuffle_partitions))
        # Keep the driver on loopback: on laptops that roam between networks,
        # Spark otherwise picks a stale interface and hangs on startup.
        .config("spark.driver.host", "127.0.0.1")
        .config("spark.driver.bindAddress", "127.0.0.1")
        .config("spark.sql.ansi.enabled", "true" if ansi else "false")
    )
    if driver_memory:
        builder = builder.config("spark.driver.memory", driver_memory)

    packages: list[str] = list(extra_packages or [])
    if graphframes:
        packages.append(GRAPHFRAMES_SPARK4 if spark_major >= 4 else GRAPHFRAMES_SPARK3)

    if delta:
        builder = (
            builder
            .config("spark.sql.extensions", "io.delta.sql.DeltaSparkSessionExtension")
            .config("spark.sql.catalog.spark_catalog",
                    "org.apache.spark.sql.delta.catalog.DeltaCatalog")
        )

    for key, value in (extra_conf or {}).items():
        builder = builder.config(key, value)

    if delta:
        # Must own spark.jars.packages: it appends delta's own coordinates to
        # whatever we pass here and overwrites anything already set.
        from delta import configure_spark_with_delta_pip
        builder = configure_spark_with_delta_pip(builder, extra_packages=packages)
    elif packages:
        builder = builder.config("spark.jars.packages", ",".join(packages))

    spark = builder.getOrCreate()
    if quiet:
        spark.sparkContext.setLogLevel("ERROR")

    if banner:
        print(f"Spark {spark.version} | Python {sys.version.split()[0]} | "
              f"Java {_java_major(java_home) if java_home else '?'} | "
              f"ANSI {spark.conf.get('spark.sql.ansi.enabled')}")
        if packages:
            print("jars:", ", ".join(packages))

    return spark


def stop_spark(spark) -> None:
    try:
        spark.stop()
    except Exception:
        pass
