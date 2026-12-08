# Storm or sensor? Anomaly detection in East Coast rainfall with time series foundation models 

Can a frozen time series foundation model (TSFM) tell a storm from a faulty sensor, when it can also see the neighboring gauges? 

Initial findings from data cleaning and EDA: 
- Loads data and filters to PORTLAND 1SW, NY station (USC00306747)
- Finds 5 nearest neighbors 
- Three nearest neighbors have good percent overlap on records (with target station), USC00304207 (92%), USC00368026 (90%), and USC00369042 (92%)

TO DO: 

1. Create labels: what is a real storm (at all four stations) vs insert a sensor anomaly (or multiple) in the main station 
2. Get baseline: 
- Rolling mean and standard deviation
- Isolation Forest
- Neighbor-based anomaly detection
3. Train each model using only the target station's historical rainfall (until 2025) 
4. Test each model (2025-2026)
5. Compare 
- Calculate two surprise scores (idea from the brief)
   -  S_alone: prediction error using only the target station's history.
   - S_context: prediction error using the target station's history and contemporaneous neighboring station observations.
- Precision
- Recall
- AUROC
- False positive rate
6. Analyze and visualize results
- Compare all four foundation models against the baselines.
- Examine cases where the target station disagrees with its neighbors.
- Determine which models benefit most from neighboring-station context.
- Create comparison tables and visualizations.


Data: COOP https://www.ncei.noaa.gov/pub/data/hpd/auto/v2/beta/15min/
- 15 minute records 

Method: 
- Test on: TimesFM, Cronos2, TiRex, Time-RCD
- First alone, then repeated with neighbors 

Meetings: 
- Wednesday at 4pm
- Friday after class  

Instructions: 

1. Run in terminal :
   
conda env create -f environment.yml

conda activate rainfall-foundation

python -m ipykernel install --user \
    --name rainfall-foundation \
    --display-name "Python (rainfall-foundation)"

