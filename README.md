# Storm or sensor? Anomaly detection in East Coast rainfall with time series foundation models 

How well can pretrained time-series models forecast rainfall and distinguish ordinary precipitation, extreme storms, and sensor faults, compared with traditional anomaly-detection baselines?

Data: COOP https://www.ncei.noaa.gov/pub/data/hpd/auto/v2/beta/15min/
- 15 minute records 

Methods: 
- Test on: TimesFM, Cronos2, TiRex, Time-RCD


**Instructions:**

Run in terminal:
   
   conda env create -f environment.yml
   
   conda activate rainfall-foundation
   
   python -m ipykernel install --user \
       --name rainfall-foundation \
       --display-name "Python (rainfall-foundation)"

   jupyter lab

**File Descriptions**

Note: Since the models have already been run, the code to run them is commented out, the notebook loads the parquet file containing the forecast data instead. To rerun the models, uncomment the model run. 

Data_Cleaning_and_EDA
- Loads data and filters to PORTLAND 1SW, NY station (USC00306747)
- Finds 5 nearest neighbors 
- Three nearest neighbors have good percent overlap on records (with target station), USC00304207 (92%), USC00368026 (90%), and USC00369042 (92%)

Meg_01_Data_Preparation_Ground_Truth 
- Adds ground truth labels to selected stations  

Project_Work
- runs TimesFM and Chronos-2 models, saves results
- performs analysis

Meg_Models_Project_Work
- runs TiRex and Time-RCD
- performs analysis 

**References**

Auer, A., Podest, P., Klotz, D., Böck, S., Klambauer, G., & Hochreiter, S. (2025). TiRex: Zero-shot forecasting across long and short horizons with enhanced in-context learning. NeurIPS 2025. https://arxiv.org/abs/2505.23719

Ansari, A. F., et al. (2025). Chronos-2: From univariate to universal forecasting. arXiv. https://arxiv.org/abs/2510.15821
Google Research. (2024). TimesFM: A decoder-only foundation model for time-series forecasting [Software]. GitHub. https://github.com/google-research/timesfm

Lan, T., Le, H. D., Li, J., He, W., Wang, M., Liu, C., & Zhang, C. (2025). Towards foundation models for zero-shot time series anomaly detection: Leveraging synthetic data and relative context discrepancy. arXiv. https://arxiv.org/abs/2509.21190

National Centers for Environmental Information. (n.d.). Cooperative Observer Network (COOP). National Oceanic and Atmospheric Administration. https://www.ncei.noaa.gov/products/land-based-station/cooperative-observer-network

**Software repositories**

Google Research. TimesFM [Computer software]. GitHub. https://github.com/google-research/timesfm

Amazon. Chronos-2 [Computer software]. Hugging Face. https://huggingface.co/amazon/chronos-2

NX-AI. TiRex [Computer software]. https://nx-ai.github.io/tirex/

THU SAIL Lab. Time-RCD [Computer software]. GitHub. https://github.com/thu-sail-lab/Time-RCD/
