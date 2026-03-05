#------------------------------------------------------------------------------
#  Name:  run_ops_reports.py
#
#  Purpose: Run reports from meta and/or qc framework repositories and email 
#           them as requested
#
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-06-28    Added Option to pass client id for QC reports
#------------------------------------------------------------------------------
###########################################  START HEADER
#Import needed Utilities
import pandas as pd
import argparse
from sys import exit
import smtplib

#Import ETL Framework Libraries
#   ETL DB
import getSqlConfig
import getSqlQCConfig
#   ETL Meta Libraries
import opsLookupUtil as lkp
import opsInsertUtil as ins
import opsUpdateUtil as upd
#   Load Libraries
import opsReportUtil as rpt

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'
html_email = ''
subject = ''

###########################################  END HEADER


###########################################  START ARGUMENT VALIDATION
#Parse Variables
parser = argparse.ArgumentParser()
parser.add_argument('-batch_name','--batch_name', help='Description', required=False)
parser.add_argument('-email','--email', help='Description', required=True)
parser.add_argument('-report_type','--report_type', help='Description', required=True)
parser.add_argument('-project_name','--project_name', help='Description', required=True)
parser.add_argument('-qc_client_id','--qc_client_id', help='QC Client id', required=False)
args = parser.parse_args()

batch_name = args.batch_name
email = args.email
report_type = args.report_type
project_name = args.project_name
qc_client_id = args.qc_client_id

#Validate Required Fields
if (
        report_type == 'file_report' or
        report_type == 'process_report' or
        report_type == 'load_report'
        ):
    if batch_name is None:
        print('batch_name argument is required')
        exit(InvalidArgsCode)

if email is None:
    print('email argument is required')
    exit(InvalidArgsCode)

if report_type is None:
    print('report_type argument is required')
    exit(InvalidArgsCode)

if project_name is None:
    print('project_name argument is required')
    exit(InvalidArgsCode)

if qc_client_id is None:
    client_id = 1
else:
    client_id = qc_client_id

MetaEngine = getSqlConfig.MetaEngine
QCEngine = getSqlQCConfig.getQCEngine()

###########################################  END ARGUMENT VALIDATION




###############################################################################################  START MAIN

print('||-------------run_ops_report.py--------------||')
print('||-----')

process_name = 'run_ops_report.py'

###########################################  START STANDARD BEGIN PROCESS LOG BLOCK
print('|| 0. Begin Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name)) 
print('||-----')

if process_name is None:
    print('|| Result: Failure')
    print('|| process_name argument is required - exiting')
    exit(InvalidArgsCode)

process_id = lkp.getProcessIdByProcessName(MetaEngine, process_name)

print('||-----')
if process_id:
    print('||     process_id: ' + str(process_id))

if process_id is None or process_id == 'None':
    process_id = ins.insertProcess(MetaEngine, process_name, None, None, None, None, None, None, None)

if process_id is None:
    print('||     process_id is not set')
    exit(errorCode)

process_log_id = ins.insertProcessLog(MetaEngine, process_id, None, None, None, None, None, None, None, None, None, None, 'RUNNING', None, None)

print('||     process_log_id: ' + str(process_log_id))
print('||-----')

###########################################  END STANDARD BEGIN PROCESS LOG BLOCK

#Get attributes from Metadata needed for process
print('|| 1. Get Batch ID')
print('||-----')

#------------file Attribs
if batch_name is None:
    print('|| No Batch Required. Moving on...')
    batch_id = 0
else:
    batch = lkp.getActiveBatchRecordByBatchName(MetaEngine,batch_name)
    if batch.shape[0] == 0:
        errorMSG = 'No Active Batch found! Exiting...'
        print('|| ' + errorMSG)
        upd.updateProcessLog(MetaEngine,process_log_id,None,None,None,None,None,None,None,None,None,None,None,failedStr,errorMSG,None)
        exit(errorCode)
    batch_id = int(batch.batch_id[0])

#------------Print
print('||     batch_name = ' + str(batch_name))
print('||     batch_id = ' + str(batch_id))
print('||     report_type = ' + str(report_type))
print('||     QC client_id = ' + str(client_id))
print('||     project_name = ' + str(project_name))
print('||     email = ' + str(email))
print('||     process_log_id = ' + str(process_log_id))

#------------Get HTML
print('||-----')
print('|| 2. Get HTML')
print('||-----')

#Standard Ops Reports
if report_type == 'file_report':
    html_email = rpt.file_report_html(MetaEngine, batch_id, batch_name)
    subject = str(project_name) + ': Frequency of Files Received for Current Batch (' + str(batch_id) + ')'
elif report_type == 'process_report':
    html_email = rpt.process_report_html(MetaEngine, batch_id, batch_name)
    subject = str(project_name) + ': Process Log Report for Current Batch (' + str(batch_id) + ')'
elif report_type == 'load_report':
    html_email = rpt.load_report_html(MetaEngine, batch_id, batch_name)
    subject = str(project_name) + ': Load Report for Current Batch (' + str(batch_id) + ')'
elif report_type == 'meta_qc_stage':
    html_email = rpt.meta_qc_stage(MetaEngine)
    subject = str(project_name) + ': Meta Check for Staging Processes'
#QC of the Metadata
elif report_type == 'meta_qc_target':
    html_email = rpt.meta_qc_target(MetaEngine)
    subject = str(project_name) + ': Meta Check for Target Processes'
elif report_type == 'meta_qc_source':
    html_email = rpt.meta_qc_source(MetaEngine)
    subject = str(project_name) + ': Meta Check for Source Processes'
elif report_type == 'date_report':
    html_email = rpt.date_report_html(MetaEngine)
    subject = str(project_name) + ': Daily File Report'
#QC Reports from QC Framework
elif report_type == 'qc_report_analysis_full':
    html_email = rpt.qc_report_analysis(QCEngine, batch_id, batch_name, client_id, report_type)
    subject = str(project_name) + ': QC Report Analysis Full'
elif report_type == 'qc_report_analysis_fail':
    html_email = rpt.qc_report_analysis(QCEngine, batch_id, batch_name, client_id, report_type)
    subject = str(project_name) + ': QC Report Analysis Failures'
elif report_type == 'qc_testcase_analysis_full':
    html_email = rpt.qc_testcase_analysis(QCEngine, batch_id, batch_name, client_id, report_type)
    subject = str(project_name) + ': QC Test Case Analysis Full'
elif report_type == 'qc_testcase_analysis_fail':
    html_email = rpt.qc_testcase_analysis(QCEngine, batch_id, batch_name, client_id, report_type)
    subject = str(project_name) + ': QC Test Case Analysis Failures'

sender = ''
email_list = email.split(',')
receivers = email_list

message = """From: """ + str(project_name) + """ Operations
To: """ +  str(email) + """
MIME-Version: 1.0
Content-type: text/html
Subject: """ +  str(subject) + """

""" + str(html_email) + """
"""

smtpObj = smtplib.SMTP('smtpxfer.dmzlb.travp.net')
smtpObj.sendmail(sender, receivers, message)
print('Successfully sent email')

###########################################  START STANDARD END PROCESS LOG BLOCK
print('|| 99. End Process Log')
print('||-----')
print('||     Process Name: ' + str(process_name))
print('||     process_log_id: ' + str(process_log_id))
print('||-----')

#Returns a string
updateCount = upd.updateProcessLog(MetaEngine, process_log_id, None, None, None, None,
    None, None, None, None, None, None, None, completedStr, completedStr + ': for report_type = ' + report_type,
    batch_id)

if updateCount != 1:
    print('|| Result: Failure')
    print('|| No process log was updated.')
    exit(errorCode)
else:
    print('|| Result: ' + str(updateCount))

###########################################  END STANDARD END PROCESS LOG BLOCK

print('||-----')
print('||----------------SUCCESS----------------||')
print('||-----')

###############################################################################################  END MAIN

