#!/usr/bin/env python
# coding: utf-8

# In[72]:


# import our library 
import pandas as pd
from pathlib import Path
from datetime import datetime 


# In[73]:


# Project paths
BASE_DIR = Path.cwd()
RAW_FOLDER = BASE_DIR/"data"/"raw"
CLEAN_FOLDER = BASE_DIR/"data"/"cleaned" 
COMBINE_FOLDER = BASE_DIR/"data"/"combined"
LOG_FOLDER = BASE_DIR/"data"/"logs"

# create folder if they don't exists
RAW_FOLDER.mkdir(parents=True, exist_ok=True)
CLEAN_FOLDER.mkdir(parents=True, exist_ok=True)
COMBINE_FOLDER.mkdir(parents=True, exist_ok=True)
LOG_FOLDER.mkdir(parents=True, exist_ok=True)

MASTER_FILE = COMBINE_FOLDER/'MASTER_DATA.CSV'
PROCESSED_FILE = BASE_DIR/'PROCESSED_FILES.TXT'


# In[74]:


BASE_DIR


# In[75]:


today = datetime.today()
today = today.strftime('%Y-%m-%d')

LOG_FILE = LOG_FOLDER/f'pipepline_{today}.log'

def log(message):
    time = datetime.now().strftime('%Y-%m-%d %H:%M:%S')

    msg = f'[{time}] {message}'
    print(msg)

    with open (LOG_FILE, 'a', encoding = 'utf-8') as file:
        file.write(msg + '/n')


# In[76]:


#load processed files
if PROCESSED_FILE.exists():
    with open(PROCESSED_FILE, 'r', encoding = 'utf-8') as file:
        processed_files = set(file.read().splitlines())
else:
    processed_file = set()
processed_file


# In[77]:


processed_file


# In[78]:


# Read files
all_files = list(RAW_FOLDER.glob('*.csv'))

new_files = [file for file in all_files if file not in processed_file]




# In[79]:


# create table
all_data = []

for file in all_files:
    df = pd.read_csv(file)
    all_data.append(df)



# In[80]:


all_data[19][['date','qty_sold']]
all_data[19] 


# In[85]:


# cleaning our data
cleaned_data = []
for file in new_files:
    try:

        #for file in all_files:
        data = pd.read_csv(file)
        # standardize column name
        data.columns = data.columns.str.lower().str.strip().str.replace(" ","_")

        # data.columns = [col.replace('_','').lower()
        #for col in data]

        # handling missing values
        before = len(data)
        data = data.dropna()
        after = len(data)
        log(f'rows removed {before - after}')

        # change the text in ware_housing region to title case, sku_code to uppercase, product name & category as title case
        data['warehouse_region'] = data['warehouse_region'].str.title()
        data['sku_code'] = data['sku_code'].str.title()
        data['product_name'] = data['product_name'].str.title()
        data['category'] = data['category'].str.title()
        log("change the text in ware_housing region to title case, sku_code to uppercase, product name & category as title case")


         # cleaning sku_code
        def fix_sku(d):
            part1 = d[0:3]
            part2 = d[-3:]
            final = part1 + '_'+ part2
            return final

        data.loc[:,'sku_code'] = data['sku_code'].apply(func=fix_sku)
        log('Fixed the sku_code')

        # fix the date
        data.loc[:, 'date-fixed'] = pd.to_datetime(arg = data['date'], errors = 'coerce', dayfirst = True, format ='mixed')
        log('fixed the date')
        data.drop(columns = ['date'], inplace = True)
        log('drop the old date')
        data.rename(columns ={'date-fixed':'date'}, inplace = True)
        log('Rename date fixed to date')

        cleaned_data.append(data)
    except Exception as error:
        log(f'error processing {file.name} {error}')


# In[86]:


#combine all data 
new_data = pd.concat(cleaned_data, ignore_index = True)


# In[87]:


#saving the cleaned data
daily_file = CLEAN_FOLDER/f'cleaned_data_(today).csv'
new_data.to_csv(daily_file, index = False)
log('saved_cleaned_data')


# In[90]:


#create and save the master data
if MASTER_FILE.exists():
    master_data = pd.read_csv(MASTER_FILE)
    log(f'master file already exists, it contains {len(master_data)} rows')
else : 
    master_data = pd.DataFrame()
    log(f'master data frame does not exist,creating a new one now')

if master_data.empty:
    master_data = new_data
    log('add the new data to empty master_data file')
else: 
    master_data = pd.concat([master_data, new_data], ignore_index = True)
    log('combine old and new data to master data')

#remove duplicate from master_data
before = len(master_data)
master_data = master_data.drop_duplicates()
after = len(master_data)
log(f'{before-after} rows was removed from the master_data')






# In[91]:


#save the master_data to the combined folder
master_data.to_csv(MASTER_FILE, index = False)
log(f'Master dataset saved')


# In[92]:


# In[76]:


# In[94]:


# mark files as processed
with open(PROCESSED_FILE, 'a', encoding = 'utf-8') as file:
    for processed in new_files:
        file.write(processed.name + '/n')
log(f'clean pipe completed succesfully')
log(f'Total master records: {len(master_data)}')


# In[ ]:




