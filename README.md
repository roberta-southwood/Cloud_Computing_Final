# Storm or sensor? Anomaly detection in East Coast rainfall with time series foundation models 

How well can pretrained time-series models forecast rainfall and distinguish ordinary precipitation, extreme storms, and sensor faults, compared with traditional anomaly-detection baselines?

Data: COOP https://www.ncei.noaa.gov/pub/data/hpd/auto/v2/beta/15min/
- 15 minute records 

Methods: 
- Test on: TimesFM, Cronos2, TiRex, Time-RCD


**Instructions:**

1. Run in terminal :
   
conda env create -f environment.yml

conda activate rainfall-foundation

python -m ipykernel install --user \
    --name rainfall-foundation \
    --display-name "Python (rainfall-foundation)"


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

