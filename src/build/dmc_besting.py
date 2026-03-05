#!/usr/bin/env python
# coding=utf-8
# script: dmc_besting.py
########################################################################
# created by            Version  created on    description
# DB Mngmt competency   V1.0     2017-03-21    It will perform IDC and besting
# Y.Tawk                V1.1     2023-01-24    Add new variable to create tables in STG schema
########################################################################
from sys import exit
from sqlalchemy import text
import pandas as pd

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'


def run_besting_sql(dbEngine,schema_name,table_name,truncate,source_data_2_best,natural_key,generate_surr_key,surrogate_key,retain_col_list, replace_existing,partition_by_cols ,order_by_cols,id_change_table,indiv_id_change_col,add_id_change_col ,house_id_change_col,site_id_change_col,drop_stg_tables, schema_stg):
    try:

        if dbEngine is None:
            print('|| >> ERROR << dbEngine argument is required')
            exit(InvalidArgsCode)
        print ('Replace single quote for case stmt')
        orderbycols = str(order_by_cols.replace("'","''"))

        sqlQuery = '''call %s.sp_dmc_besting (cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar),cast('%s' as varchar))''' %  (schema_stg,schema_name,table_name,natural_key,generate_surr_key,surrogate_key,orderbycols,partition_by_cols,retain_col_list,source_data_2_best,replace_existing,truncate,id_change_table,indiv_id_change_col,add_id_change_col,house_id_change_col,site_id_change_col,'n',drop_stg_tables,'y','DLF','999','', schema_stg)

        print(sqlQuery)
        result = dbEngine.execute(sqlQuery)
        print ('|| Result: Success')
        print ('||-----')
    except Exception as e:
        errorStr = '|| >> ERROR << (dba_partition_log_update): ' + str(e)
        print(errorStr)
        exit (errorStr)

def usage():
    print('|| >> Usage: dmc_besting.py')
    print('|| >>        Create stage table insert and merge table.')
    print('|| >> ')
    print('|| >> Args: --dbEngine             - SQLAlchemy Engine connection')
    print('|| >>       --schema_name          - The schema to connect to')
    print('|| >>       --table_name           - Name of Existing Table')
    print('|| >>       --truncate             - Truncate Base Fact table when Y is passed, default is without Truncate i.e.N, must have to pass source_data_2_best N')
    print('|| >>       --source_data_2_best   - When Y process will use source data to best this will only be used if replace_existing =Y')
    print('|| >>       --natural_key          - Columns to compare (comma separated) used for IDC and when replace_existing = Y is specified')
    print('|| >>       --generate_surr_key    - Pass Y or N default is N')
    print('|| >>       --surrogate_key        - Pass the surrogate Key Column NAME')
    print('|| >>       --retain_col_list      - columns used to retain value from base')
    print('|| >>       --partition_by_cols    - Comma delimited list of columns used for Partition By Clause')
    print('|| >>       --order_by_cols        - Comma delimited list used for OrderBy Clause of Row_Number Function')
    print('|| >>       --id_change_table      - default is cr_id_change')
    print('|| >>       --indiv_id_change_col  - Indiv ID Change column')
    print('|| >>       --add_id_change_col    - Residence ID Change column')
    print('|| >>       --house_id_change_col  - Household ID Change column')
    print('|| >>       --site_id_change_col   - Site ID Change column')
    print('|| >>       --drop_stg_tables      - drop stg table')
    print('|| >>       --p_pid                - process ID - DLF HardCoded DLF')
    print('|| >>       --p_client_project_id  - Client project id - DLF HardCoded 999')
    print('|| >>       --p_filename           - filename - DLF HardCoded empty')
    print('|| >>       --p_schema_stg         - stg schema where temporary tables will be created for DMC')

#--------------------------------------------------------------------------
#-- RUN DMC
#--------------------------------------------------------------------------
def run_dmc(dbEngine,schema_name,table_name,truncate,source_data_2_best,natural_key,generate_surr_key,surrogate_key,retain_col_list, replace_existing,partition_by_cols ,order_by_cols,id_change_table,indiv_id_change_col,add_id_change_col ,house_id_change_col,site_id_change_col,drop_stg_tables, schema_stg):
    #####################
    # It's Tricky to Rock
    #####################
    try:
        print('|| >> DMC Script Begin...')
        # Validate that we've got all the args needed
        if dbEngine is None:
            print('|| >> ERROR << dbEngine argument is required')
            usage()
            exit(InvalidArgsCode)
        if table_name is None:
            print('|| >> ERROR << table_name argument is required')
            usage()
            exit(InvalidArgsCode)
        if natural_key is None:
            print('|| >> ERROR << natural_key argument is required')
            usage()
            exit(InvalidArgsCode)
        if partition_by_cols is None:
            print('|| >> ERROR << partition_by_cols argument is required')
            usage()
            exit(InvalidArgsCode)
        if order_by_cols is None:
            print('|| >> ERROR << order_by_cols argument is required')
            usage()
            exit(InvalidArgsCode)

        if retain_col_list is None:
            create_process_log_id_col = 'create_process_log_id'

        print('|| >> Executing Generated SQL Statements')
        run_besting_sql(dbEngine,schema_name,table_name,truncate,source_data_2_best,natural_key,generate_surr_key,surrogate_key,retain_col_list,replace_existing,partition_by_cols ,order_by_cols,id_change_table,indiv_id_change_col,add_id_change_col ,house_id_change_col,site_id_change_col,drop_stg_tables, schema_stg)

        print('|| >> Table Load is Complete')
    except Exception as e:
        errorStr = 'ERROR: run_dmc' + str(e)
        return errorStr
