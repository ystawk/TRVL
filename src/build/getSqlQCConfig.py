#------------------------------------------------------------------------------
#  Name: getSqlConfig.py
#   $Id: getSqlQCConfig.py 1403 2019-11-19 22:07:56Z PCLC0\ttran $
#
#  Purpose:  Get Connection to Postgres
#
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-07-06    Added Autocommit=yes
#  Y. Tawk   2022-01-18    Added ability to get password from Secrets Manager
#  Y. Tawk   2022-01-24    Added port argument
#------------------------------------------------------------------------------
import os
import base64
import pandas as pd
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
        configFile = curDir + '/.pgConfig'

        dbConfig = pd.read_csv(configFile, delimiter='|', names=['var','value'], index_col='var')

        valueObj = dbConfig.loc[varname]
        valueStr = valueObj[0]

        return valueStr
    except Exception as e:
        errorStr = 'ERROR: ' + str(e)
        return errorStr

def get_secret(secret_name,region_name,profile_name):

    # Create a Secrets Manager client
    # session = boto3.session.Session(profile_name=profile_name) ## For EC2 instance. profile_name not needed if instance profile is turned on
    session = boto3.session.Session()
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
#engine = create_engine('postgresql://scott:tiger@localhost/mydatabase')
def getSQLAlchemyConnectStr():
    try:
        curDir = os.getcwd()
        configFile = curDir + '/.pgConfig'

        # added fillna function to replace NaN with empty string.
        dbConfig = pd.read_csv(configFile, delimiter='|', names=['var','value'], index_col='var').fillna('')

        dbHost = dbConfig.loc['host']
        dbPort = dbConfig.loc['port']
        dbUser = dbConfig.loc['qc_user']
        
        ### Begin SecretsManager
        useSecretsManager = dbConfig.loc['qc_useSecretsManager']

        if str(useSecretsManager[0]) == 'True':
            
            secret_name = dbConfig.loc['qc_secret_name']
            region_name = dbConfig.loc['qc_region_name']
            profile_name = str(dbConfig.loc['qc_profile_name'][0])
            profile_name = 'default' if profile_name =='' else profile_name

            dbPassword = get_secret (secret_name[0], region_name[0],profile_name)
        else:
            dbPassword = dbConfig.loc['qc_password']
            dbPassword = base64.b64decode(str(dbPassword[0]).encode("utf-8")).decode("utf-8", "ignore")
        ### End SecretsManager
        
        dbDatabase = dbConfig.loc['qc_database']
        dbConnectStr = "postgresql+psycopg2://" + dbUser[0] + ":"
        dbConnectStr += dbPassword + "@"
        dbConnectStr += dbHost[0] + ":" + dbPort[0] + "/" + dbDatabase[0]

        return dbConnectStr

    except Exception as e:
        errorStr = 'ERROR: ' + str(e)
        return errorStr


def getSQLAlchemyConnectMsg():
    try:

        dbUser = getEnv('qc_user')
        dbTrusted = getEnv('sql_trusted')
        myMsg = "connecting to database with DB account: " + str(dbUser)

        if dbTrusted.lower() == "yes":
            currentUsername = getpass.getuser()
            myMsg = "connecting to database with your OS account: " + str(currentUsername)

        return str(myMsg)

    except Exception as e:
        errorStr = 'ERROR: ' + str(e)
        return errorStr


def getQCEngine():
    try:
        QCEngine = sa.create_engine(getSQLAlchemyConnectStr(), echo=False)
        return QCEngine
    except Exception as e:
        errorStr = 'ERROR: ' + str(e)
        return errorStr


