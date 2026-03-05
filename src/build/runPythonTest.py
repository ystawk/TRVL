# Use this code snippet in your app.
# If you need more information about configurations
# or implementing the sample code, visit the AWS docs:
# https://aws.amazon.com/developer/language/python/

import getSqlConfig
import getLoadConfig
import getSqlQCConfig
import opsLookupUtil as lkp
import pandas as pd
from sqlalchemy import text

if __name__ == '__main__':
    
    # meta engine test
    MetaEngine = getSqlConfig.getMetaEngine()
    print ('metaEngine is : ' + str(MetaEngine))
    dbUser = getSqlConfig.getEnv('meta_user')
    print('|| connecting to database with user account: ' + dbUser)
    process_name = 'run_stage_load.py'
    process_id = lkp.getProcessIdByProcessName(MetaEngine, process_name)
    print('|| Process ID: ' + str(process_id))
    ## SF test
    LoadEngine = getLoadConfig.LoadEngine
    print ('LoadEngine is : ' + str(LoadEngine))
    loadUser = getLoadConfig.getEnv('user')
    print ('User is : ' + loadUser)
    #sqlQuery = '''CREATE OR REPLACE TABLE MARTECH_MID_LOAD.NODE
#(
#  NID BIGINT autoincrement start 1 increment 1,
#  SOURCE_CODE VARCHAR(8000) NULL,
#  SOURCE_KEY VARCHAR(8000) NULL,
#  CREATE_DATE DATETIME NULL,
#  MASTER_FLAG BOOLEAN NULL
#);
#
#CREATE OR REPLACE TABLE MARTECH_MID_LOAD.EDGE
#( NID_L BIGINT NULL,
#  NID_R BIGINT NULL,
#  CREATE_DATE DATETIME NULL
#);
#
#CREATE OR REPLACE TABLE MARTECH_MID_LOAD.MASTER
#(
#  MASTER_ID BIGINT NULL,
#  NID BIGINT NULL,
#  CREATE_DATE DATETIME NULL
#);

#CREATE OR REPLACE TABLE MARTECH_MID_LOAD.LKP_MASTER
#(
#  MASTER_ID BIGINT NULL,
#  SOURCE_CODE VARCHAR(8000) NULL,
#  SOURCE_KEY VARCHAR(8000) NULL,
#  NID BIGINT NULL,
#  CREATE_DATE DATETIME NULL,
#  ID_CHANGE_FLAG BOOLEAN NULL
#);'''
    ## To execute SQL
#    LoadConn = LoadEngine.connect()
#    print ('|| connected to SF successfully')
#    sqlList = sqlQuery.split(';')
#    for sqlQuery in sqlList:
#        if sqlQuery != '':
#            print ('|| Running Query ...' + str (sqlQuery))
#            sqlQuery = text(sqlQuery)
#            result = LoadConn.execute(sqlQuery.execution_options(autocommit=True))
#            print ('|| success!')
#            print ('|| --------')
#    LoadConn.close ()
    
    ## To read data
    readQuery = text ('DESCRIBE USER ' + loadUser)
    result = pd.read_sql(readQuery, LoadEngine)
    print('|| Connected to SF. Result is :')
    print (result)
    ##############
    
    #QC test
    # QCEngine = getSqlQCConfig.getQCEngine()
    # print ('QCEngine is : ' + str(QCEngine))
    # dbUser = getSqlQCConfig.getEnv('meta_user')
    # print('|| connecting to database with user account: ' + dbUser)
    # sqlQuery = '''SELECT ct.client_testcase_id,  
    #                      ct.testcase_id,   
    #                      ct.package_id
    #                FROM  CLIENT_TESTCASE AS ct
    #               LIMIT 1;'''
    # sqlQuery = text(sqlQuery)
    # result = pd.read_sql(sqlQuery, QCEngine)
    # print('|| Connected to QC database. Result is :')
    # print (result)