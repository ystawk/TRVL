#------------------------------------------------------------------------------
#  Name:
#   $Id: getLoadConfig.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $: $Revision: 1418 $
#
#  Purpose:  Get Connection to Snowflake
#
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-07-06    Added Autocommit=yes
#  Y.Tawk    2023-01-23    Added ability to get password from Secrets Manager.
#                          Added ability to connect with a specific role to SF
#  Y.Tawk    2023-01-24    Added Okta authentication
#  Y.Tawk    2023-04-03    Add authenticator URL as a variable in .snowflakeInfo
#------------------------------------------------------------------------------
import os
import base64
import pandas as pd
#import snowflake.connector
from snowflake.sqlalchemy import URL
import sqlalchemy as sa

## libraries for AWS secretsmanager
import boto3
from botocore.exceptions import ClientError
import json

def getEnv(varname):
    try:
        if varname is None:
            print('varname argument is required')
            exit(99)

        curDir = os.getcwd()
        configFile = curDir + '/.snowflakeInfo'

        dbConfig = pd.read_csv(configFile, delimiter='|', names=['var','value'], index_col='var')

        valueObj = dbConfig.loc[varname]
        valueStr = valueObj[0]

        return valueStr
    except Exception as e:
        errorStr = 'ERROR: ' + str(e)
        return errorStr

def get_secret(secret_name,region_name,profile_name):

    # Create a Secrets Manager client

    session = boto3.session.Session() #For EC2, if Instance configuration is on, we don't need to pass profile name
    client = session.client(
        service_name='secretsmanager',
        region_name=region_name
    )

    try:
        get_secret_value_response = client.get_secret_value(SecretId=secret_name)
    except ClientError as e:
        # For a list of exceptions thrown, see
        # https://docs.aws.amazon.com/secretsmanager/latest/apireference/API_GetSecretValue.html
        raise e

    # Decrypts secret using the associated KMS key.
    secretDict = json.loads(get_secret_value_response['SecretString'])
    dbPassword = secretDict['password']
    return dbPassword
    
#SQLAlchemy
curDir = os.getcwd()
configFile = curDir + '/.snowflakeInfo'

snow_params=pd.read_csv(configFile, delimiter='|', names=['var','value'], index_col='var').fillna('')

snowUser=snow_params.loc['user']
snowAccount=snow_params.loc['account']
### Begin SecretsManager
useSecretsManager = snow_params.loc['useSecretsManager']

if str(useSecretsManager[0]) == 'True':
  secret_name = snow_params.loc['secret_name']
  region_name = snow_params.loc['region_name']
  profile_name = str(snow_params.loc['profile_name'][0])
  profile_name = 'default' if profile_name =='' else profile_name
  snowPassword = get_secret (secret_name[0], region_name[0],profile_name)
else:
  snowPassword = snow_params.loc['password']
  snowPassword = base64.b64decode(str(snowPassword[0]).encode("utf-8")).decode("utf-8", "ignore")
### End SecretsManager
auth_url=snow_params.loc['auth_url']
snowDatabase=snow_params.loc['database']
snowSchema=snow_params.loc['schema']
snowWarehouse=snow_params.loc['warehouse']
snowRole=snow_params.loc['role']
bucket_name=snow_params.loc['bucket_name']
bucket_inbound=snow_params.loc['bucket_inbound']
bucket_archive=snow_params.loc['bucket_archive']
bucket_kms=snow_params.loc['bucket_kms']
stg_schema=snow_params.loc['stg_schema']
tgt_schema=snow_params.loc['tgt_schema']
dmc_path=snow_params.loc['dmc_path']

if snowRole[0] == '':
  LoadEngine = sa.create_engine(URL(
      user=snowUser[0],
      password=snowPassword,
      account=snowAccount[0],
      database=snowDatabase[0],
      schema=stg_schema[0],
      warehouse=snowWarehouse[0],
      autocommit=True))
else:
  LoadEngine = sa.create_engine(URL(
      user=snowUser[0],
      password=snowPassword,
      account=snowAccount[0],
      database=snowDatabase[0],
      schema=stg_schema[0],
      warehouse=snowWarehouse[0],
      role=snowRole[0],
      autocommit=True))
