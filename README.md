# Storm or sensor? Anomaly detection in East Coast rainfall with time series foundation models 

Can a frozen time series foundation model (TSFM) tell a storm from a faulty sensor, when it can also see the neighboring gauges? 

To do: labels, build the environment, begin test 

Data: COOP https://www.ncei.noaa.gov/pub/data/hpd/auto/v2/beta/15min/
- 15 minute records 

Method: 
- Test on: TimesFM, Cronos2, TiRex, Time-RCD
- First alone, then repeated with neighbors 

Meetings: 
- Wednesday at 4pm
- Friday after class  

Initial findings from data cleaning and EDA: 
- Loads data and filters to PORTLAND 1SW, NY station (USC00306747)
- Finds 5 nearest neighbors 
- Three nearest neighbors have good percent overlap on records, USC00304207 (92%), USC00368026 (90%), and USC00369042 (92%)


Instructions: 

1. Run in terminal :
   
conda env create -f environment.yml

conda activate rainfall-foundation

python -m ipykernel install --user \
    --name rainfall-foundation \
    --display-name "Python (rainfall-foundation)"

