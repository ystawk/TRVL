#------------------------------------------------------------------------------
#  Name: opsReportUtil
#
#  Purpose:  Report utility functions for metadata framework tables
#
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-12-23    Updated
#  C.Palmer  2023-01-04    removed any alias of "do" reserved word
#                          in postgresql, isnull to coalesce
#  C.Palmer  2023-07-11    Updated filre_report_html query
#  Y. Tawk   2023-08-31    Updated file_report_html query to include object_type view
#------------------------------------------------------------------------------
#   $Id: opsReportUtil.py 1335 2019-06-19 14:10:30Z PCLC0\ttran $
import os
import pandas as pd
from sqlalchemy import text

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

def file_report_html(MetaEngine, batch_id, batch_name):
    sql_query="""
    SELECT dd.object_name, dd.rank_num, a.filename,
    CAST(a.file_received_date as varchar(20)) as file_received_date,
    CAST(a.expected_row_count as varchar(10)) as expected_row_count,
    CAST(a.row_count as varchar(10)) as row_count,
    CAST(a.fm_good_record_count as varchar(10)) as fm_good_record_count,
    CAST(a.stg_good_record_count as varchar(10)) as stg_good_record_count,
    CASE WHEN COALESCE(row_count,0) = 0 THEN CAST(COALESCE(a.fm_good_record_count,0) - COALESCE(a.stg_good_record_count,0) as varchar(10)) 
         ELSE CAST(COALESCE(a.row_count, a.fm_good_record_count) - COALESCE(a.stg_good_record_count,0) - COALESCE(dd.header_row_count,0) as varchar(10))
     END as stg_drop_record_count, 
    dd.receipt_frequency, 
    CAST(ldf.created_date as varchar(20)) as created_date, 
    CAST(ldf.file_id as varchar(10)) as file_id
    FROM (
    				SELECT db.*, s.receipt_frequency,
    					ROW_NUMBER() OVER (ORDER BY object_name ASC) as rank_num
    				FROM DATA_OBJECT db
    				JOIN SOURCE s
    				  ON db.object_id = s.source_id
    				WHERE object_type in ('file', 'view')
    				  AND COALESCE(category,'') <> 'CDI'
    				) dd
    			LEFT JOIN (
    				SELECT object_id, file_id, created_date,
    					   ROW_NUMBER() OVER (PARTITION BY object_id ORDER BY created_date DESC) as rank_num
    				FROM DATA_FILE df
    				) ldf
    			  ON dd.object_id = ldf.object_id
    			 AND ldf.rank_num = 1
    			LEFT JOIN (
    				SELECT
    					d.*
    				FROM (
    						SELECT df.*, bdf.batch_id, db.object_name, s.receipt_frequency, s.cr_flag,
    							CASE WHEN COALESCE(s.sub_category,'') = 'full_refresh' THEN ROW_NUMBER() OVER (PARTITION BY df.object_id ORDER BY df.file_id DESC) ELSE 1 END as rank_num
    						FROM DATA_FILE df
    						JOIN BATCH_DATA_FILE bdf
    							ON df.file_id = bdf.file_id
    						JOIN SOURCE s
    							ON df.object_id = s.source_id
    						JOIN DATA_OBJECT db
    							ON s.source_id = db.object_id
    						WHERE bdf.batch_id = :batch_id
    					) d
    					JOIN BATCH_DATA_FILE bdf
    						ON d.file_id = bdf.file_id
    					   AND bdf.batch_id = :batch_id
    				WHERE d.rank_num = 1
    				) a
    			  ON dd.object_id = a.object_id
    			ORDER BY
    				dd.object_name
    """

    sql_query = text(sql_query)

    df = pd.read_sql(sql_query, MetaEngine, params={'batch_id': batch_id})

    tableHTML = """
    <head><style>
    p { font-family:Calibri,Arial; font-size: 11px; color: #24220B; } 
    .product { color: #ffffff; font-weight: bold; } 
    .error { background-color: #940000; color: #ffffff; font-weight: bold; } 
    .warning { background-color: #ff9400; font-weight: bold; } 
    th	{ border-width: 1px; border-style: solid; border-color: #94927B; background-color: #9CB6D6; font-family:Calibri,Arial; font-size: 12px; color: #ffffff; } 
    td	{ border-width: 1px; border-style: solid; border-color: #94927B; font-family:Calibri,Arial; font-size: 11px; white-space: nowrap } 
    </style></head> 
    <p style="font-family:Calibri,Arial; font-size: 16px; color: #94927B; font-weight:bold;">Process Log Report for """ + str(batch_name) + """ batch = """ + str(batch_id) + """</p>
    <table border="1">
    <tr>
    <th>Expected Feed</th>
    <th>File Name</th>
    <th>Date Received</th>
    <th>Expected Count</th>
    <th>Row Count</th>
    <th>Stage Good Count</th>
    <th>Staging Dropped Count</th>
    <th>Frequency</th>
    <th>Message</th>
    </tr>
    
    """

    for index, x in df.iterrows():
        tableHTML = tableHTML + '<tr>'

        #Expected Feed
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.object_name[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.object_name[index]

        tableHTML = tableHTML + '</td>'

        #Filename
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.filename[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.filename[index]

        tableHTML = tableHTML + '</td>'

        #Received Date
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.file_received_date[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.file_received_date[index]

        tableHTML = tableHTML + '</td>'

        #Expected Count
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.expected_row_count[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.expected_row_count[index]

        tableHTML = tableHTML + '</td>'

        #Row Count
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.row_count[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.row_count[index]

        tableHTML = tableHTML + '</td>'


        #Stage Good Record Count
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.stg_good_record_count[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.stg_good_record_count[index]

        tableHTML = tableHTML + '</td>'

        #Stage Bad Record Count
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p'

        if df.stg_drop_record_count[index] == "0":
            tableHTML = tableHTML + ' class=good>'
        elif df.stg_drop_record_count[index] is None:
            tableHTML = tableHTML + '>'
        else:
            tableHTML = tableHTML + ' class=warning>'

        if df.stg_drop_record_count[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.stg_drop_record_count[index]

        tableHTML = tableHTML + '</td>'

        #Receipt Frequency
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.receipt_frequency[index] is None:
            tableHTML = tableHTML + 'ADHOC'
        else:
            tableHTML = tableHTML + df.receipt_frequency[index]

        tableHTML = tableHTML + '</td>'

       #Message
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p'

        if df.receipt_frequency[index] != "DAILY":
            if df.filename[index] is None:
                tableHTML = tableHTML + '>'
                if df.created_date[index] is None:
                    tableHTML = tableHTML + 'NEVER RECEIVED'
                else:
                    tableHTML = tableHTML + df.created_date[index]
                tableHTML = tableHTML + ' ('
                if df.file_id[index] is None:
                    tableHTML = tableHTML + 'No File'
                else:
                    tableHTML = tableHTML + df.file_id[index]
                tableHTML = tableHTML + ') last file seen'
            elif df.filename[index] is not None:
                if df.stg_drop_record_count[index] == "0":
                    tableHTML = tableHTML + ' class=good>File Received without Issues '
                elif df.stg_drop_record_count[index] != "0":
                        tableHTML = tableHTML + ' class=warning>File Received with Dropped Records '

        elif df.receipt_frequency[index] == "DAILY":
            if df.filename[index] is None:
                tableHTML = tableHTML + ' class=error>MISSING: '
                if df.created_date[index] is None:
                    tableHTML = tableHTML + 'NEVER RECEIVED'
                else:
                    tableHTML = tableHTML + df.created_date[index]
                tableHTML = tableHTML + ' ('
                if df.file_id[index] is None:
                    tableHTML = tableHTML + 'No File'
                else:
                    tableHTML = tableHTML + df.file_id[index]
                tableHTML = tableHTML + ') last file seen'
            elif df.filename[index] is not None:
                if df.stg_drop_record_count[index] == "0":
                    tableHTML = tableHTML + ' class=good>File Received without Issues '
                elif df.stg_drop_record_count[index] != "0":
                        tableHTML = tableHTML + ' class=warning>File Received with Dropped Records '

        tableHTML = tableHTML + '</td>'

        #End Row
        tableHTML = tableHTML + '</tr>'

    tableHTML = tableHTML + '</table>'

    return tableHTML


def process_report_html(MetaEngine, batch_id, batch_name):
    sql_query = """

    SELECT  p.process_name, p.process_type, pl.start_time, pl.end_time,
        CAST((pl.end_time - pl.start_time) AS VARCHAR(30)) as duration,
		pl.status, pl.error_row_count, pl.status_message,
		row_number() OVER (ORDER BY pl.start_time ASC) as rank_num,
		pl.inserted_rows, pl.updated_rows
    FROM PROCESS_LOG pl
    JOIN PROCESS p
    ON pl.process_id = p.process_id
    WHERE pl.batch_id = :batch_id
    ORDER BY pl.process_log_id

    """

    sql_query = text(sql_query)

    df = pd.read_sql(sql_query, MetaEngine, params={'batch_id': batch_id}, coerce_float=False)

    tableHTML = """
    <head><style>
    p { font-family: Calibri ,Arial; font-size: 11px; color: #24220B; }
    .product { color: #ffffff; font-weight: bold; }
    .error { background-color: #940000; color: #ffffff; font-weight: bold; }
    .warning { background-color: #ff9400; font-weight: bold; }
    th	{ border-width: 1px; border-style: solid; border-color: #94927B; background-color: #9CB6D6; font-family:Calibri,Arial; font-size: 12px; color: #ffffff; }
    td	{ border-width: 1px; border-style: solid; border-color: #94927B; font-family:Calibri,Arial; font-size: 11px; white-space: nowrap }
    </style></head>
    <p style="font-family:Calibri,Arial; font-size: 16px; color: #94927B; font-weight:bold;">Process Log Records for """ + str(
        batch_name) + """ batch = """ + str(batch_id) + """</p>
    <table border="1">
    <tr>
    <th>Orchestration<br>Process Name</th>
    <th>Process Type</th>
    <th>Start Time</th>
    <th>End Time</th>
    <th>Duration</th>
    <th>Status</th>
    <th>Inserts</th>
    <th>Updates</th>
    <th>Errors</th>
    </tr>

    """

    for index, x in df.iterrows():
        tableHTML = tableHTML + '<tr>'

        # Process Name
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.process_name[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.process_name[index]

        tableHTML = tableHTML + '</td>'

        # Process Type
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.process_type[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.process_type[index]

        tableHTML = tableHTML + '</td>'

        # Start Time
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.start_time[index] is None or pd.isnull(df.start_time[index]):
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + str(df.start_time[index])

        tableHTML = tableHTML + '</td>'

        # End Time
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.end_time[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + str(df.end_time[index])

        tableHTML = tableHTML + '</td>'

        # Duration
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.duration[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + str(df.duration[index])

        tableHTML = tableHTML + '</td>'

        # Status
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p'

        if df.status[index] == "FAILED":
            tableHTML = tableHTML + ' class=error>'
        elif df.error_row_count[index] is None:
            tableHTML = tableHTML + '>'
        elif df.error_row_count[index] > 0:
            tableHTML = tableHTML + ' class=warning>'
        else:
            tableHTML = tableHTML + '>'

        if df.status_message[index] is None:
            tableHTML = tableHTML + 'SUCCESS'
        else:
            tableHTML = tableHTML + df.status_message[index]

        tableHTML = tableHTML + '</td>'

        # Inserts
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.inserted_rows[index] is None or pd.isnull(df.inserted_rows[index]):
            tableHTML = tableHTML + '0'
        else:
            tableHTML = tableHTML + str(df.inserted_rows[index].astype(int))

        tableHTML = tableHTML + '</td>'

        # Updates
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.updated_rows[index] is None or pd.isnull(df.updated_rows[index]):
            tableHTML = tableHTML + '0'
        else:
            tableHTML = tableHTML + str(df.updated_rows[index].astype(int))

        tableHTML = tableHTML + '</td>'

        # Errors
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p'

        if df.error_row_count[index] is None or pd.isnull(df.error_row_count[index]):
            tableHTML = tableHTML + '>'
        elif df.error_row_count[index] > 0:
            tableHTML = tableHTML + ' class=warning>'
        else:
            tableHTML = tableHTML + '>'

        if df.error_row_count[index] is None or pd.isnull(df.error_row_count[index]):
            tableHTML = tableHTML + '0'
        else:
            tableHTML = tableHTML + str(df.error_row_count[index].astype(int))

        tableHTML = tableHTML + '</td>'

        # End Row
        tableHTML = tableHTML + '</tr>'

    tableHTML = tableHTML + '</table>'

    return tableHTML


def load_report_html(MetaEngine, batch_id, batch_name):
    sql_query = """
    
    SELECT  bdf.batch_id
            ,db.object_id
            ,df.file_id
            ,df.filename
            ,db.object_description
            ,df.stg_good_record_count
            ,SUM(df.stg_good_record_count) OVER (PARTITION BY df.object_id) as all_stg_good_record_count
            ,pl2.inserted_rows
            ,COALESCE(pl2.updated_rows,0) as updated_rows
            ,COALESCE(pl2.inserted_rows,0)+COALESCE(pl2.updated_rows,0) as tgt_count
            ,pl2.full_refresh_ind
		    ,row_number() OVER (ORDER BY db.object_id, df.file_id) as rank_num
	FROM DATA_OBJECT db
    JOIN DATA_FILE df
      ON df.object_id=db.object_id
    JOIN BATCH_DATA_FILE bdf
      ON bdf.file_id = df.file_id
     AND bdf.batch_id = :batch_id
    JOIN (SELECT ipl1.*, object_name as stage_target_object_name FROM PROCESS_LOG ipl1 LEFT JOIN DATA_OBJECT db on ipl1.target_id = db.object_id) pl
      ON bdf.batch_id=pl.batch_id
     AND df.object_id=pl.source_id
     AND df.file_id=pl.src_file_id
    JOIN (SELECT ipl2.*, db.object_name as target_source_object_name, tv.full_refresh_ind FROM PROCESS_LOG ipl2 LEFT JOIN DATA_OBJECT db on ipl2.source_id = db.object_id  LEFT JOIN target_view tv on tv.target_id = ipl2.target_id)  pl2
      ON  bdf.batch_id=pl2.batch_id
     AND ( pl.stage_target_object_name = pl2.target_source_object_name OR
            pl.stage_target_object_name = REPLACE(pl2.target_source_object_name, '__', '_'))
    ORDER BY db.object_id, df.file_id
    """

    sql_query = text(sql_query)

    df = pd.read_sql(sql_query, MetaEngine, params={'batch_id': batch_id}, coerce_float=False)

    tableHTML = """
    <head><style>
    p { font-family: Calibri ,Arial; font-size: 11px; color: #24220B; }
    .product { color: #ffffff; font-weight: bold; }
    .error { background-color: #940000; color: #ffffff; font-weight: bold; }
    .warning { background-color: #ff9400; font-weight: bold; }
    th	{ border-width: 1px; border-style: solid; border-color: #94927B; background-color: #9CB6D6; font-family:Calibri,Arial; font-size: 12px; color: #ffffff; }
    td	{ border-width: 1px; border-style: solid; border-color: #94927B; font-family:Calibri,Arial; font-size: 11px; white-space: nowrap }
    </style></head>
    <p style="font-family:Calibri,Arial; font-size: 16px; color: #94927B; font-weight:bold;">Load Report for """ + str(batch_name) + """ batch = """ + str(
        batch_id) + """</p>
    <table border="1">
    <tr>
    <th>Batch ID</th>
    <th>File ID</th>
    <th>Filename</th>
    <th>Description</th>
    <th>File Stage Count</th>
    <th>Source Stage Count</th>
    <th>Inserts</th>
    <th>Updates</th>
    <th>Target Count</th>
    <th>Full Refresh Ind</th>
    </tr>

    """
    previous_insert_count = 1
    previous_update_count = 1
    previous_tgtcnt_count = 1
    previous_fullref_count = 1
    previous_srccnt_count = 1

    for index, x in df.iterrows():
        tableHTML = tableHTML + '<tr>'

        # Batch ID
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.batch_id[index] is None or pd.isnull(df.batch_id[index]):
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + str(df.batch_id[index])

        tableHTML = tableHTML + '</td>'

        # File ID
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.file_id[index] is None or pd.isnull(df.file_id[index]):
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + str(df.file_id[index])

        tableHTML = tableHTML + '</td>'

        # Filename
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.filename[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + str(df.filename[index])

        tableHTML = tableHTML + '</td>'

        # Description
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.object_description[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + str(df.object_description[index])

        tableHTML = tableHTML + '</td>'

        # File Stage Count
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.stg_good_record_count[index] is None or pd.isnull(df.stg_good_record_count[index]):
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + str(df.stg_good_record_count[index])

        tableHTML = tableHTML + '</td>'

        #####################################################################
        # BEGIN DECLARATION AND INITIALIZATION OF ROWSPAN COUNTERS
        #####################################################################
        insert_count = 0
        update_count = 0
        tgtcnt_count = 0
        fullref_count = 0
        srccnt_count = 0

        for j, y in df.iterrows():
            #print(df_dupe.file_cnt[j])
            if df.inserted_rows[j] == df.inserted_rows[index] and df.object_id[j] == df.object_id[index]:
                insert_count = insert_count + 1

            if df.updated_rows[j] == df.updated_rows[index] and df.object_id[j] == df.object_id[index]:
                update_count = update_count + 1

            if df.tgt_count[j] == df.tgt_count[index] and df.object_id[j] == df.object_id[index]:
                tgtcnt_count = tgtcnt_count + 1

            if df.full_refresh_ind[j] == df.full_refresh_ind[index] and df.object_id[j] == df.object_id[index]:
                fullref_count = fullref_count + 1

            if df.all_stg_good_record_count[j] == df.all_stg_good_record_count[index] and df.object_id[j] == df.object_id[index]:
                srccnt_count = srccnt_count + 1

        #####################################################################
        # END DECLARATION AND INITIALIZATION OF ROWSPAN COUNTERS
        #####################################################################


        #####################################################################
        # Source Stage Count
        #####################################################################
        if previous_srccnt_count > 1:
            previous_srccnt_count = previous_srccnt_count - 1
        else:
            if srccnt_count > 1:
                if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                    tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap rowspan="{}"'.format(srccnt_count)
                else:
                    tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap rowspan="{}"'.format(srccnt_count)

            else:
                if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                    tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p'
                else:
                    tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p'

            if int(df.all_stg_good_record_count[index]) != int(df.tgt_count[index]) and str(df.full_refresh_ind[index]).upper() == 'Y' :   # <-- add the condition for the full referesh ind == Y
            #if df.all_stg_good_record_count[index] != df.tgt_count[index] and df.full_refresh_ind[index] == 1:  # <-- add the condition for the full referesh ind == Y
                tableHTML = tableHTML + ' class=warning>'
            else:
                tableHTML = tableHTML + ' class=good>'

            if df.all_stg_good_record_count[index] is None or pd.isnull(df.all_stg_good_record_count[index]):
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.all_stg_good_record_count[index])

            tableHTML = tableHTML + '</td>'
            previous_srccnt_count = srccnt_count

        #####################################################################
        # Inserts
        #####################################################################
        if previous_insert_count > 1:
            previous_insert_count = previous_insert_count - 1
        else:
            if insert_count > 1:
                if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                    tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap rowspan="{}"><p>'.format(insert_count)
                else:
                    tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap rowspan="{}"><p>'.format(insert_count)


            else:
                if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                    tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
                else:
                    tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.inserted_rows[index] is None or pd.isnull(df.inserted_rows[index]):
                tableHTML = tableHTML + 'NULL'
            else:
                tableHTML = tableHTML + str(df.inserted_rows[index].astype(int))

            tableHTML = tableHTML + '</td>'
            previous_insert_count = insert_count

        #####################################################################
        # Updates
        #####################################################################
        if previous_update_count > 1:
            previous_update_count = previous_update_count - 1
        else:
            if update_count > 1:
                if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                    tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap rowspan="{}"><p>'.format(update_count)
                else:
                    tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap rowspan="{}"><p>'.format(update_count)

            else:
                if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                    tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
                else:
                    tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.updated_rows[index] is None or pd.isnull(df.updated_rows[index]):
                tableHTML = tableHTML + 'NULL'
            else:
                tableHTML = tableHTML + str(df.updated_rows[index].astype(int))

            tableHTML = tableHTML + '</td>'
            previous_update_count = update_count

        #####################################################################
        # Target Counts
        #####################################################################
        if previous_tgtcnt_count > 1:
            previous_tgtcnt_count = previous_tgtcnt_count - 1
        else:
            if tgtcnt_count > 1:
                if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                    tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap rowspan="{}"><p'.format(tgtcnt_count)
                else:
                    tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap rowspan="{}"><p'.format(tgtcnt_count)

            else:
                if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                    tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p'
                else:
                    tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p'

            if int(df.all_stg_good_record_count[index]) != int(df.tgt_count[index]) and str(df.full_refresh_ind[index]).upper() == 'Y' :   # <-- add the condition for the full referesh ind == Y
                tableHTML = tableHTML + ' class=warning>'
            else:
                tableHTML = tableHTML + ' class=good>'

            if df.tgt_count[index] is None or pd.isnull(df.tgt_count[index]): #or pd.isnull(df.updated_rows[index]):
                tableHTML = tableHTML + 'NULL'
            else:
                tableHTML = tableHTML + str(df.tgt_count[index].astype(int))

            tableHTML = tableHTML + '</td>'
            previous_tgtcnt_count = tgtcnt_count

        #####################################################################
        # Full Refresh Ind
        #####################################################################
        if previous_fullref_count > 1:
            previous_fullref_count = previous_fullref_count - 1
        else:
            if fullref_count > 1:
                if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                    tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap rowspan="{}"><p>'.format(fullref_count)
                else:
                    tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap rowspan="{}"><p>'.format(fullref_count)

            else:
                if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                    tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
                else:
                    tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.full_refresh_ind[index] is None or pd.isnull(df.full_refresh_ind[index]):     #None or pd.isnull(df.updated_rows[index]):
                tableHTML = tableHTML + 'NULL'
            else:
                tableHTML = tableHTML + str(df.full_refresh_ind[index])

            tableHTML = tableHTML + '</td>'
            previous_fullref_count = fullref_count



        #####################################################################
        # End Row
        #####################################################################
        tableHTML = tableHTML + '</tr>'

    tableHTML = tableHTML + '</table>'

    return tableHTML


def meta_qc_stage(MetaEngine):
    sql_query = """

    SELECT
        s.source_code,
        db.filename_pattern,
        s.stage_name,
        t.target_name,
        CASE WHEN COALESCE(db.filename_pattern,'') = '' THEN 'Error'
             WHEN COALESCE(s.stage_name,'') = '' THEN 'Error'
             WHEN sf.source_id IS NULL THEN 'Error'
             WHEN COALESCE(t.target_name,'') = '' THEN 'Error'
             WHEN sfc.source_id IS NULL THEN 'Error'
          ELSE 'Success'
        END as status,
        CASE WHEN COALESCE(db.filename_pattern,'') = '' THEN 'Error: does not have a filename_pattern in DATA_OBJECT, which is required for file registration.'
             WHEN COALESCE(s.stage_name,'') = '' THEN 'Error: does not have a stage table specified in SOURCE.stage_name, which is required for staging.'
             WHEN sf.source_id IS NULL THEN 'Error: does not have a SOURCE_FEED record, which is required for staging.'
             WHEN COALESCE(t.target_name,'') = '' THEN 'Error: does not have a TARGET record specified.  This means that the SOURCE_FEED.target_object_name is missing OR does not have a record in TARGET.'
             WHEN sfc.source_id IS NULL THEN 'Error: No Columns have been configured for this source in SOURCE_FEED_COLUMN.'
        END as message,
        CASE WHEN sfc.source_id IS NULL THEN 'N' ELSE 'Y' END as src_columns_flg,
        row_number() OVER (ORDER BY s.source_code ASC) as rank_num
    FROM SOURCE s
    JOIN DATA_OBJECT db
      ON s.source_id = db.object_id
    LEFT JOIN SOURCE_FEED sf
      ON s.source_id = sf.source_id
    LEFT JOIN TARGET t
      ON sf.target_object_name = t.target_name
    LEFT JOIN (
    	SELECT source_id, count(*) as field_cnt FROM SOURCE_FEED_COLUMN GROUP BY source_id
    	) sfc
    ON s.source_id = sfc.source_id
    WHERE s.source_type = 'file'
      AND COALESCE(s.category,'') <> 'CDI'
    ORDER BY s.source_code

    """

    sql_query = text(sql_query)

    df = pd.read_sql(sql_query, MetaEngine, coerce_float = False)

    tableHTML = """
    <head><style>
    p { font-family:Calibri,Arial; font-size: 11px; color: #24220B; } 
    .product { color: #ffffff; font-weight: bold; } 
    .error { background-color: #940000; color: #ffffff; font-weight: bold; } 
    .warning { background-color: #ff9400; font-weight: bold; } 
    .th	{ border-width: 1px; border-style: solid; border-color: #94927B; background-color: #9CB6D6; font-family:Calibri,Arial; font-size: 12px; color: #ffffff; } 
    td	{ border-width: 1px; border-style: solid; border-color: #94927B; font-family:Calibri,Arial; font-size: 11px; white-space: nowrap } 
    </style></head> 
    <p style="font-family:Calibri,Arial; font-size: 16px; color: #94927B; font-weight:bold;">Staging Metadata QC Check</p>
    <table border="1">
    <tr>
    <th class=th>Status</th>
    <th class=th>Source Code/Name</th>
    <th class=th>File Name Pattern</th>
    <th class=th>Base Stage Name</th>
    <th class=th>Source Feed Columns</th>
    <th class=th>Target Object for View</th>
    </tr>
    """

    for index, x in df.iterrows():
        tableHTML = tableHTML + '<tr>'

        # Status
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p'

        if df.status[index] == 'Success':
            tableHTML = tableHTML + ' class=good>'
        else:
            tableHTML = tableHTML + ' class=error>'

        if df.status[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.status[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.status[index]

        tableHTML = tableHTML + '</td>'

        # Source Name
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.source_code[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.source_code[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.source_code[index]

        tableHTML = tableHTML + '</td>'

        # File Name Pattern
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.filename_pattern[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.filename_pattern[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.filename_pattern[index]

        tableHTML = tableHTML + '</td>'

        # Base Stage Name
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.stage_name[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.stage_name[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.stage_name[index]

        tableHTML = tableHTML + '</td>'

        # Source Feed Columns
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.src_columns_flg[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.src_columns_flg[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.src_columns_flg[index]

        tableHTML = tableHTML + '</td>'

        # Target Object for View
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.target_name[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.target_name[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.target_name[index]

        tableHTML = tableHTML + '</td>'

        if df.status[index] != 'Success':
            tableHTML = tableHTML + '</tr><tr><td colspan=6 class=error><p class=error>' + df.message[index] + '</p></td>'

        # End Row
        tableHTML = tableHTML + '</tr>'

    tableHTML = tableHTML + '</table>'

    return tableHTML


def meta_qc_target(MetaEngine):
    sql_query = """

    SELECT
        tv.mdb_table_name,
        CASE WHEN t1.target_id IS NULL THEN 'N' ELSE 'Y' END as mdb_table_flg,
        tv.source_object_name,
        CASE WHEN s1.source_id IS NULL THEN 'N' ELSE 'Y' END as source_object_flg,
        CASE WHEN s2.source_type = 'file' THEN RIGHT(source_object_name,LEN(source_object_name)-7) ELSE 'N/A' END as file_object_name,
        CASE WHEN s2.source_type = 'file' THEN CASE WHEN s2.source_id IS NULL THEN 'N' ELSE 'Y' END ELSE 'N/A' END as file_object_flg,
        CASE WHEN COALESCE(mdb_table_name,'') = '' THEN 'Warning'
             WHEN t1.target_id IS NULL THEN 'Error'
             WHEN COALESCE(tv.source_object_name,'') = '' THEN 'Error'
             WHEN s1.source_id IS NULL THEN 'Error'
             WHEN s2.source_type = 'file' THEN
                CASE WHEN s2.source_id IS NULL THEN 'Error'
                ELSE 'Success'
                END
          ELSE 'Success'
        END as status,
        CASE WHEN COALESCE(mdb_table_name,'') = '' THEN 'This is possible, but rare.  Valid reason might be a custom process, such as name-value pair pivot.'
             WHEN t1.target_id IS NULL THEN 'The mdb_table_name provided does not exist as a TARGET.'
             WHEN COALESCE(tv.source_object_name,'') = '' THEN 'There is no source_object_name provided.'
             WHEN s1.source_id IS NULL THEN 'The source_object_name does not exist as a SOURCE.'
             WHEN s2.source_type = 'file' THEN
                CASE WHEN s2.source_id IS NULL THEN 'For file-driven table-loads, the source_object_name does not exist in SOURCE using the name provided.'
                ELSE 'Success'
                END
          ELSE 'Success'
        END as message,
        row_number() OVER (ORDER BY tv.mdb_table_name ASC) as rank_num
    FROM TARGET_VIEW tv
    LEFT JOIN TARGET t1
      ON tv.mdb_table_name = t1.target_name
    LEFT JOIN SOURCE s1
      ON tv.source_object_name = s1.source_code
    LEFT JOIN SOURCE s2
      ON RIGHT(source_object_name,LEN(source_object_name)-7) = s2.source_code
     AND s2.source_type = 'file'
    ORDER BY tv.mdb_table_name
    
    """

    sql_query = text(sql_query)

    df = pd.read_sql(sql_query, MetaEngine, coerce_float = False)

    tableHTML = """
    <head><style>
    p { font-family:Calibri,Arial; font-size: 11px; color: #24220B; } 
    .product { color: #ffffff; font-weight: bold; } 
    .error { background-color: #940000; color: #ffffff; font-weight: bold; } 
    .warning { background-color: #ff9400; font-weight: bold; } 
    .th	{ border-width: 1px; border-style: solid; border-color: #94927B; background-color: #9CB6D6; font-family:Calibri,Arial; font-size: 12px; color: #ffffff; } 
    td	{ border-width: 1px; border-style: solid; border-color: #94927B; font-family:Calibri,Arial; font-size: 11px; white-space: nowrap } 
    </style></head> 
    <p style="font-family:Calibri,Arial; font-size: 16px; color: #94927B; font-weight:bold;">Target View Metadata QC Check</p>
    <table border="1">
    <tr>
    <th class=th>Status</th>
    <th class=th>Target Name</th>
    <th class=th>Target Flag</th>
    <th class=th>Source Object Name</th>
    <th class=th>Source Object Flag</th>
    <th class=th>Source is File-Driven</th>
    <th class=th>File-Driven Source Name</th>
    </tr>
    
    """

    for index, x in df.iterrows():
        tableHTML = tableHTML + '<tr>'

        # Status
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p'

        if df.status[index] == 'Success':
            tableHTML = tableHTML + ' class=good>'
        elif df.status[index] == 'Warning':
            tableHTML = tableHTML + ' class=warning>'
        else:
            tableHTML = tableHTML + ' class=error>'

        if df.status[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.status[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.status[index]

        tableHTML = tableHTML + '</td>'

        # Target Name
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.mdb_table_name[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.mdb_table_name[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.mdb_table_name[index]

        tableHTML = tableHTML + '</td>'

        # Target Flag
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.mdb_table_flg[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.mdb_table_flg[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.mdb_table_flg[index]

        tableHTML = tableHTML + '</td>'

        # Source Object Name
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.source_object_name[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.source_object_name[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.source_object_name[index]

        tableHTML = tableHTML + '</td>'

        # Source Object Flag
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.source_object_flg[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.source_object_flg[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.source_object_flg[index]

        tableHTML = tableHTML + '</td>'

        # Source if File-Driven
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.file_object_flg[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.file_object_flg[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.file_object_flg[index]

        tableHTML = tableHTML + '</td>'

        # File-Driven Source Name
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.file_object_name[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.file_object_name[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.file_object_name[index]

        tableHTML = tableHTML + '</td>'

        if df.status[index] == 'Warning':
            tableHTML = tableHTML + '</tr><tr><td colspan=7 class=warning><p class=warning>' + df.message[index] + '</p></td>'
        elif df.status[index] == 'Error':
            tableHTML = tableHTML + '</tr><tr><td colspan=7 class=error><p class=error>' + df.message[index] + '</p></td>'

        # End Row
        tableHTML = tableHTML + '</tr>'

    tableHTML = tableHTML + '</table>'

    return tableHTML


def meta_qc_source(MetaEngine):
    sql_query = """

    SELECT
        s.source_code,
        s.category,
        s.sub_category,
        tv.source_object_name,
        tv.full_refresh_ind,
        tv.archive_table_ind,
        tv.fact_or_dimension,
        CASE WHEN COALESCE(source_object_name,'') = '' THEN 'Error'
             WHEN COALESCE(sub_category,'') = 'incremental' AND full_refresh_ind <> 'N' THEN 'Warning'
             WHEN COALESCE(sub_category,'') = 'full_refresh' AND full_refresh_ind <> 'Y' THEN 'Warning'
             WHEN COALESCE(sub_category,'') = 'full_refresh' AND fact_or_dimension <> 'COPY' THEN 'Warning'
             WHEN fact_or_dimension = 'COPY' AND archive_table_ind <> 'Y' THEN 'Warning'
          ELSE 'Success'
        END as status,
        CASE WHEN COALESCE(source_object_name,'') = '' THEN 'This File Source has no corresponding Table Load.'
             WHEN COALESCE(sub_category,'') = 'incremental' AND full_refresh_ind <> 'N' THEN 'Incremental file should not be configured as a full_refresh table load.'
             WHEN COALESCE(sub_category,'') = 'full_refresh' AND full_refresh_ind <> 'Y' THEN 'Full Refresh file should not be configured as an incremental load.'
             WHEN COALESCE(sub_category,'') = 'full_refresh' AND fact_or_dimension <> 'COPY' THEN 'Full Refresh file.  Consider loading as a COPY, rather than DIMENSION load.'
             WHEN fact_or_dimension = 'COPY' AND archive_table_ind <> 'Y' THEN 'Table is not being archived and will be dropped every load.  Consider archiving.'
          ELSE 'Success'
        END as message,
        row_number() OVER (ORDER BY s.source_code ASC) as rank_num
    FROM SOURCE s
    LEFT JOIN TARGET_VIEW tv
      ON s.source_code = RIGHT(tv.source_object_name,LEN(tv.source_object_name)-7)
    WHERE s.source_type = 'file'
      AND COALESCE(s.category,'') NOT IN ('CDI','DataSource')
      AND COALESCE(s.sub_category,'') <> 'Suppression'
    ORDER BY s.source_code
    
    """

    sql_query = text(sql_query)

    df = pd.read_sql(sql_query, MetaEngine, coerce_float = False)

    tableHTML = """
    <head><style>
    p { font-family:Calibri,Arial; font-size: 11px; color: #24220B; } 
    .product { color: #ffffff; font-weight: bold; } 
    .error { background-color: #940000; color: #ffffff; font-weight: bold; } 
    .warning { background-color: #ff9400; font-weight: bold; } 
    .th	{ border-width: 1px; border-style: solid; border-color: #94927B; background-color: #9CB6D6; font-family:Calibri,Arial; font-size: 11px; color: #ffffff; } 
    td	{ border-width: 1px; border-style: solid; border-color: #94927B; font-family:Calibri,Arial; font-size: 11px; white-space: nowrap } 
    </style></head> 
    <p style="font-family:Calibri,Arial; font-size: 16px; color: #94927B; font-weight:bold;">File Load Metadata QC Check</p>
    <table border="1">
    <tr>
    <th class=th>Status</th>
    <th class=th>Source Code</th>
    <th class=th>Category</th>
    <th class=th>Sub-Category</th>
    <th class=th>Source Object Name</th>
    <th class=th>Full Refresh Indicator</th>
    <th class=th>Archive Indicator</th>
    <th class=th>Load Type</th>
    </tr>
    
    """

    for index, x in df.iterrows():
        tableHTML = tableHTML + '<tr>'

        # Status
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p'

        if df.status[index] == 'Success':
            tableHTML = tableHTML + ' class=good>'
        elif df.status[index] == 'Warning':
            tableHTML = tableHTML + ' class=warning>'
        else:
            tableHTML = tableHTML + ' class=error>'

        if df.status[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.status[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.status[index]

        tableHTML = tableHTML + '</td>'

        # Target Name
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.source_code[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.source_code[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.source_code[index]

        tableHTML = tableHTML + '</td>'

        # Target Flag
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.category[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.category[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.category[index]

        tableHTML = tableHTML + '</td>'

        # Source Object Name
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.sub_category[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.sub_category[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.sub_category[index]

        tableHTML = tableHTML + '</td>'

        # Source Object Flag
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.source_object_name[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.source_object_name[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.source_object_name[index]

        tableHTML = tableHTML + '</td>'

        # File-Driven Source Name
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.full_refresh_ind[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.full_refresh_ind[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.full_refresh_ind[index]

        tableHTML = tableHTML + '</td>'

        # Source if File-Driven
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.archive_table_ind[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.archive_table_ind[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.archive_table_ind[index]

        tableHTML = tableHTML + '</td>'

        # Source if File-Driven
        if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.fact_or_dimension[index] is None:
            tableHTML = tableHTML + 'N/A'
        elif df.fact_or_dimension[index] == '':
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.fact_or_dimension[index]

        tableHTML = tableHTML + '</td>'

        if df.status[index] == 'Warning':
            tableHTML = tableHTML + '</tr><tr><td colspan=8 class=warning><p class=warning>' + df.message[index] + '</p></td>'
        elif df.status[index] == 'Error':
            tableHTML = tableHTML + '</tr><tr><td colspan=8 class=error><p class=error>' + df.message[index] + '</p></td>'

        # End Row
        tableHTML = tableHTML + '</tr>'

    tableHTML = tableHTML + '</table>'

    return tableHTML


def date_report_html(MetaEngine): # same as file_report_html, but based on a day, not a batch
    sql_query = """
    SELECT dd.object_name, dd.rank_num, a.filename, 
    CAST(a.file_received_date as varchar(20)) as file_received_date,
    CAST(a.expected_row_count as varchar(10)) as expected_row_count,
    CAST(a.row_count as varchar(10)) as row_count, 
    CAST(a.fm_good_record_count as varchar(10)) as fm_good_record_count, 
    CAST(a.stg_good_record_count as varchar(10)) as stg_good_record_count, 
    CAST(COALESCE(a.fm_good_record_count,a.row_count) - COALESCE(a.stg_good_record_count,0) - COALESCE(dd.header_row_count,0) as varchar(10)) as stg_drop_record_count, 
    dd.receipt_frequency, 
    CAST(ldf.created_date as varchar(20)) as created_date, 
    CAST(ldf.file_id as varchar(10)) as file_id
    FROM (
    				SELECT db.*, s.receipt_frequency,
    					ROW_NUMBER() OVER (ORDER BY object_name ASC) as rank_num
    				FROM DATA_OBJECT db
    				JOIN SOURCE s
    				  ON db.object_id = s.source_id
    				WHERE object_type = 'file'
    				  AND COALESCE(category,'') <> 'CDI'
    				) dd
    			LEFT JOIN (
    				SELECT object_id, file_id, created_date,
    					   ROW_NUMBER() OVER (PARTITION BY object_id ORDER BY created_date DESC) as rank_num
    				FROM DATA_FILE df
    				) ldf
    			  ON dd.object_id = ldf.object_id
    			 AND ldf.rank_num = 1
    			LEFT JOIN (
    				SELECT
    					d.*
    				FROM (
    						SELECT df.*, bdf.batch_id, db.object_name, s.receipt_frequency, s.cr_flag,
    							CASE WHEN COALESCE(s.sub_category,'') = 'full_refresh' THEN ROW_NUMBER() OVER (PARTITION BY df.object_id ORDER BY df.file_id DESC) ELSE 1 END as rank_num
    						FROM DATA_FILE df
    						JOIN BATCH_DATA_FILE bdf
    							ON df.file_id = bdf.file_id
    						JOIN SOURCE s
    							ON df.object_id = s.source_id
    						JOIN DATA_OBJECT db
    							ON s.source_id = db.object_id
							JOIN BATCH b
							    ON bdf.batch_id = b.batch_id
                            WHERE end_time BETWEEN NOW() AND NOW() + interval '1 day'
    					) d
    					JOIN BATCH_DATA_FILE bdf
    						ON d.file_id = bdf.file_id
    					   AND bdf.batch_id = d.batch_id
    				WHERE d.rank_num = 1
    				) a
    			  ON dd.object_id = a.object_id
    			ORDER BY
    				dd.object_name
    """

    sql_query = text(sql_query)

    df = pd.read_sql(sql_query, MetaEngine)

    tableHTML = """
    <head><style>
    p { font-family:Calibri,Arial; font-size: 11px; color: #24220B; } 
    .product { color: #ffffff; font-weight: bold; } 
    .error { background-color: #940000; color: #ffffff; font-weight: bold; } 
    .warning { background-color: #ff9400; font-weight: bold; } 
    th	{ border-width: 1px; border-style: solid; border-color: #94927B; background-color: #9CB6D6; font-family:Calibri,Arial; font-size: 12px; color: #ffffff; } 
    td	{ border-width: 1px; border-style: solid; border-color: #94927B; font-family:Calibri,Arial; font-size: 11px; white-space: nowrap } 
    </style></head> 
    <p style="font-family:Calibri,Arial; font-size: 16px; color: #94927B; font-weight:bold;">Process Log Report for Today</p>
    <table border="1">
    <tr>
    <th>Expected Feed</th>
    <th>File Name</th>
    <th>Date Received</th>
    <th>Expected Count</th>
    <th>Row Count</th>
    <th>Stage Good Count</th>
    <th>Staging Dropped Count</th>
    <th>Frequency</th>
    <th>Message</th>
    </tr>

    """

    for index, x in df.iterrows():
        tableHTML = tableHTML + '<tr>'

        # Expected Feed
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.object_name[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.object_name[index]

        tableHTML = tableHTML + '</td>'

        # Filename
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.filename[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.filename[index]

        tableHTML = tableHTML + '</td>'

        # Received Date
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.file_received_date[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.file_received_date[index]

        tableHTML = tableHTML + '</td>'

        # Expected Count
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.expected_row_count[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.expected_row_count[index]

        tableHTML = tableHTML + '</td>'

        # Row Count
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.row_count[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.row_count[index]

        tableHTML = tableHTML + '</td>'

        # Stage Good Record Count
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.stg_good_record_count[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.stg_good_record_count[index]

        tableHTML = tableHTML + '</td>'

        # Stage Bad Record Count
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p'

        if df.stg_drop_record_count[index] == "0":
            tableHTML = tableHTML + ' class=good>'
        elif df.stg_drop_record_count[index] is None:
            tableHTML = tableHTML + '>'
        else:
            tableHTML = tableHTML + ' class=warning>'

        if df.stg_drop_record_count[index] is None:
            tableHTML = tableHTML + 'N/A'
        else:
            tableHTML = tableHTML + df.stg_drop_record_count[index]

        tableHTML = tableHTML + '</td>'

        # Receipt Frequency
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

        if df.receipt_frequency[index] is None:
            tableHTML = tableHTML + 'ADHOC'
        else:
            tableHTML = tableHTML + df.receipt_frequency[index]

        tableHTML = tableHTML + '</td>'

        # Message
        if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
            tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p'
        else:
            tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p'

        if df.receipt_frequency[index] != "DAILY":
            if df.filename[index] is None:
                tableHTML = tableHTML + '>'
                if df.created_date[index] is None:
                    tableHTML = tableHTML + 'NEVER RECEIVED'
                else:
                    tableHTML = tableHTML + df.created_date[index]
                tableHTML = tableHTML + ' ('
                if df.file_id[index] is None:
                    tableHTML = tableHTML + 'No File'
                else:
                    tableHTML = tableHTML + df.file_id[index]
                tableHTML = tableHTML + ') last file seen'
            elif df.filename[index] is not None:
                if df.stg_drop_record_count[index] == "0":
                    tableHTML = tableHTML + ' class=good>File Received without Issues '
                elif df.stg_drop_record_count[index] != "0":
                    tableHTML = tableHTML + ' class=warning>File Received with Dropped Records '

        elif df.receipt_frequency[index] == "DAILY":
            if df.filename[index] is None:
                tableHTML = tableHTML + ' class=error>MISSING: '
                if df.created_date[index] is None:
                    tableHTML = tableHTML + 'NEVER RECEIVED'
                else:
                    tableHTML = tableHTML + df.created_date[index]
                tableHTML = tableHTML + ' ('
                if df.file_id[index] is None:
                    tableHTML = tableHTML + 'No File'
                else:
                    tableHTML = tableHTML + df.file_id[index]
                tableHTML = tableHTML + ') last file seen'
            elif df.filename[index] is not None:
                if df.stg_drop_record_count[index] == "0":
                    tableHTML = tableHTML + ' class=good>File Received without Issues '
                elif df.stg_drop_record_count[index] != "0":
                    tableHTML = tableHTML + ' class=warning>File Received with Dropped Records '

        tableHTML = tableHTML + '</td>'

        # End Row
        tableHTML = tableHTML + '</tr>'

    tableHTML = tableHTML + '</table>'

    return tableHTML


def qc_report_analysis(QCEngine, batch_id, batch_name, client_id=1, report_type='qc_report_analysis_fail'):
    if report_type != 'qc_report_analysis_fail':
        result_status = 'HelloWorld'
    else:
        result_status = 'PASS'

    sql_query="""
    SELECT *
    FROM (
      SELECT ta.batch_id,
             CAST (p.package_id AS NUMERIC (10, 2)) AS package_id,
             p.package_name,
             tc.report_name,
             at.analysis_type,
             CAST (ta.field_val as varchar(20)) as field_val,
             CAST (ta.field_cnt_new as varchar(20)) as field_cnt_new,
             CAST (ta.field_cnt_old as varchar(20)) as field_cnt_old,
             CAST (ta.deviation as varchar(20)) as deviation,
             CAST (ta.threshold as varchar(20)) as threshold,
             ta.result_status,
             ta.analysis_result_id,
             ROW_NUMBER() OVER (PARTITION BY p.package_id ORDER BY tc.report_name) AS rank_num
      FROM   REPORT_ANALYSIS AS ta
             INNER JOIN
             ANALYSIS_TYPE AS at
             ON ta.analysis_type_id = at.analysis_type_id
             INNER JOIN
             REPORT AS tc
             ON ta.report_id = tc.report_id
             INNER JOIN
             PACKAGE AS p
             ON ta.package_id = p.package_id
      WHERE  ta.batch_id = :batch_id
             AND ta.client_id = :client_id
             AND ta.result_status <> :result_status
      UNION ALL
      SELECT DISTINCT 0,
                      CAST (p.package_id AS NUMERIC (10, 2)) - 0.1,
                      p.package_name,
                      NULL,
                      NULL,
                      NULL,
                      NULL,
                      NULL,
                      NULL,
                      NULL,
                      NULL,
                      0,
                      0
      FROM   REPORT_ANALYSIS AS ta
             INNER JOIN
             ANALYSIS_TYPE AS at
             ON ta.analysis_type_id = at.analysis_type_id
             INNER JOIN
             REPORT AS tc
             ON ta.report_id = tc.report_id
             INNER JOIN
             PACKAGE AS p
             ON ta.package_id = p.package_id
      WHERE  ta.batch_id = :batch_id
             AND ta.client_id = :client_id
             AND ta.result_status <> :result_status
      ) a
    ORDER BY package_id, report_name
        """

    sql_query = text(sql_query)

    df = pd.read_sql(sql_query, QCEngine, params={'batch_id': batch_id,'client_id': client_id,'result_status': result_status})

    tableHTML = """
    <head><style>
    p { font-family:Calibri,Arial; font-size: 11px; color: #24220B; } 
    .product { color: #ffffff; font-weight: bold; } 
    .error { background-color: #940000; color: #ffffff; font-weight: bold; } 
    .warning { background-color: #ff9400; font-weight: bold; } 
    th	{ border-width: 1px; border-style: solid; border-color: #94927B; background-color: #9CB6D6; font-family:Calibri,Arial; font-size: 12px; color: #ffffff; } 
    td	{ border-width: 1px; border-style: solid; border-color: #94927B; font-family:Calibri,Arial; font-size: 11px; white-space: nowrap } 
    </style></head> 
    <p style="font-family:Calibri,Arial; font-size: 16px; color: #94927B; font-weight:bold;">QC Control Report Analysis Report for """ + str(batch_name) + """ batch = """ + str(batch_id) + """</p>
    <table border="1">
    <tr>
    <th>Batch</th>
    <th>Package Name</th>
    <th>Report Name</th>
    <th>Analysis Type</th>
    <th>Value</th>
    <th>New Count Value</th>
    <th>Old Count Value</th>
    <th>Actual Deviation</th>
    <th>Allowed Deviation</th>
    <th>Threshold</th>
    <th>Result Status</th>
    </tr>
    
    """

    for index, x in df.iterrows():
        tableHTML = tableHTML + '<tr>'

        if df.batch_id[index] == 0:
            tableHTML = tableHTML + '<td>&nbsp;</td>'
            tableHTML = tableHTML + '<td colspan=10 bgcolor=#94927B><p class=product>'
            if df.package_name[index] is None:
                tableHTML = tableHTML + 'NULL'
            else:
                tableHTML = tableHTML + str(df.package_name[index])
            tableHTML = tableHTML + '</p></td></tr>'
        else:

        #batch_id
            if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.batch_id[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.batch_id[index])

            tableHTML = tableHTML + '</p></td>'

        #package_name
            if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            tableHTML = tableHTML + '&nbsp;</p></td>'

        #report_name
            if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.report_name[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.report_name[index])

            tableHTML = tableHTML + '</p></td>'

        #analysis_type
            if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.analysis_type[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.analysis_type[index])

            tableHTML = tableHTML + '</p></td>'

        #field_val
            if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.field_val[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.field_val[index])

            tableHTML = tableHTML + '</p></td>'

         #field_cnt_new
            if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.field_cnt_new[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.field_cnt_new[index])

            tableHTML = tableHTML + '</p></td>'

         #field_cnt_new
            if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.field_cnt_old[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.field_cnt_old[index])

            tableHTML = tableHTML + '</p></td>'

         #field_cnt_old
            if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.field_cnt_old[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.field_cnt_old[index])

            tableHTML = tableHTML + '</p></td>'

         #deviation
            if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.deviation[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.deviation[index])

            tableHTML = tableHTML + '</p></td>'

         #threshold
            if float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.threshold[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.threshold[index])

            tableHTML = tableHTML + '</p></td>'

         #RESULT
            if df.result_status[index].upper() != 'PASS':
                tableHTML = tableHTML + '<td nowrap><p class="warning">'
            elif float(df.rank_num[index])/2 == round(df.rank_num[index]/2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.result_status[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.result_status[index])

            tableHTML = tableHTML + '</td>'

            #End Row
            tableHTML = tableHTML + '</tr>'

    tableHTML = tableHTML + '</table>'

    return tableHTML


def qc_testcase_analysis(QCEngine, batch_id, batch_name, client_id=1, report_type='qc_testcase_analysis_fail'):
    if report_type != 'qc_testcase_analysis_fail':
        result_status = 'HelloWorld'
    else:
        result_status = 'PASS'

    sql_query = """
SELECT *
FROM (
    SELECT ta.batch_id,
         CAST (p.package_id AS NUMERIC (10, 2)) AS package_id,
         p.package_name,
         tc.testcase_name,
         tc.testcase_desc,
         tc.testcase_sql,
         CAST (ta.testcase_val as varchar(20)) as testcase_val,
         CAST (ta.compare_val as varchar(20)) as compare_val,
         CAST (ta.deviation as varchar(20)) as deviation,
         CAST (ta.threshold as varchar(20)) as threshold,
         ta.result_status,
         ta.testcase_analysis_id,
         ROW_NUMBER() OVER (PARTITION BY p.package_id ORDER BY tc.testcase_name) AS rank_num
    FROM   TESTCASE_ANALYSIS AS ta
         INNER JOIN
         ANALYSIS_TYPE AS at
         ON ta.analysis_type_id = at.analysis_type_id
         INNER JOIN
         TESTCASE AS tc
         ON ta.testcase_id = tc.testcase_id
         INNER JOIN
         PACKAGE AS p
         ON ta.package_id = p.package_id
    WHERE  ta.batch_id = :batch_id
         AND ta.client_id = :client_id
         AND ta.result_status <> :result_status
    UNION ALL
    SELECT DISTINCT 0,
                  CAST (p.package_id AS NUMERIC (10, 2)) - 0.1,
                  p.package_name,
                  NULL,
                  NULL,
                  NULL,
                  NULL,
                  NULL,
                  NULL,
                  NULL,
                  NULL,
                  0,
                  0
    FROM   TESTCASE_ANALYSIS AS ta
         INNER JOIN
         ANALYSIS_TYPE AS at
         ON ta.analysis_type_id = at.analysis_type_id
         INNER JOIN
         TESTCASE AS tc
         ON ta.testcase_id = tc.testcase_id
         INNER JOIN
         PACKAGE AS p
         ON ta.package_id = p.package_id
    WHERE  ta.batch_id = :batch_id
         AND ta.client_id = :client_id
         AND ta.result_status <> :result_status
      ) a
    ORDER BY package_id, testcase_name
"""

    sql_query = text(sql_query)

    df = pd.read_sql(sql_query, QCEngine,
                     params={'batch_id': batch_id, 'client_id': client_id, 'result_status': result_status})

    tableHTML = """
    <head><style>
    p { font-family:Calibri,Arial; font-size: 11px; color: #24220B; } 
    .product { color: #ffffff; font-weight: bold; } 
    .error { background-color: #940000; color: #ffffff; font-weight: bold; } 
    .warning { background-color: #ff9400; font-weight: bold; } 
    .err_head	{color:#94927B; font-size: 12px; font-weight:bold; } 
    th	{ border-width: 1px; border-style: solid; border-color: #94927B; background-color: #9CB6D6; font-family:Calibri,Arial; font-size: 12px; color: #ffffff; } 
    td	{ border-width: 1px; border-style: solid; border-color: #94927B; font-family:Calibri,Arial; font-size: 11px; white-space: nowrap } 
    </style></head> 
    <p style="font-family:Calibri,Arial; font-size: 16px; color: #94927B; font-weight:bold;">QC Test Case Analysis Report for """ + str(batch_name) + """ batch = """ + str(
        batch_id) + """</p><table border="1">
    <tr>
    <th>Batch</th>
    <th>Package Name</th>
    <th>Test Case Name</th>
    <th>Returned Value</th>
    <th>Compare Value</th>
    <th>Actual Deviation</th>
    <th>Allowed Deviation</th>
    <th>Result Status</th>
    </tr>

    """

    for index, x in df.iterrows():
        tableHTML = tableHTML + '<tr>'

        if df.batch_id[index] == 0:
            tableHTML = tableHTML + '<td>&nbsp;</td>'
            tableHTML = tableHTML + '<td colspan=7 bgcolor=#94927B><p class=product>'
            if df.package_name[index] is None:
                tableHTML = tableHTML + 'NULL'
            else:
                tableHTML = tableHTML + str(df.package_name[index])
            tableHTML = tableHTML + '</p></td></tr>'
        else:

            # batch_id
            if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.batch_id[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.batch_id[index])

            tableHTML = tableHTML + '</p></td>'

            # package_name
            if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            tableHTML = tableHTML + '&nbsp;</p></td>'

            # testcase_name
            if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.testcase_name[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.testcase_name[index])

            tableHTML = tableHTML + '</p></td>'

            # testcase_val
            if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.testcase_val[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.testcase_val[index])

            tableHTML = tableHTML + '</p></td>'

            # compare_val
            if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.compare_val[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.compare_val[index])

            tableHTML = tableHTML + '</p></td>'

            # deviation
            if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.deviation[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.deviation[index])

            tableHTML = tableHTML + '</p></td>'

            # threshold
            if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.threshold[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.threshold[index])

            tableHTML = tableHTML + '</p></td>'

            # RESULT
            if df.result_status[index].upper() != 'PASS':
                tableHTML = tableHTML + '<td nowrap><p class="warning">'
            elif float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.result_status[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + str(df.result_status[index])

            tableHTML = tableHTML + '</td>'

            # End Row
            tableHTML = tableHTML + '</tr>'

            if df.result_status[index].upper() != 'PASS':
                tableHTML = tableHTML + '<tr><td colspan=2><p align=right class=err_head>Test Description</td><td bgcolor=#ffffff colspan=6><p>' + \
                            df.testcase_desc[index] + '</td></tr>'
                tableHTML = tableHTML + '<tr><td colspan=2><p align=right class=err_head>Test SQL</td><td bgcolor=#ffffff colspan=6><p>' + \
                            df.testcase_sql[index] + '</td></tr>'

    tableHTML = tableHTML + '</table>'

    return tableHTML


def provider_report_html(MetaEngine, provider_name, hour_threshold):
    sql_query = """
        SELECT *, ROW_NUMBER() OVER (PARTITION BY provider_name ORDER BY source_code) as rank_num
        FROM (
            SELECT
                s.source_code,
                CAST(df.file_received_date as varchar(20)) as last_received,
                df.filename,
                ROW_NUMBER() OVER (PARTITION BY s.source_code ORDER BY df.file_received_date DESC) as rw_cnt,
                p.provider_name,
                CAST(EXTRACT(hour from now() - file_received_date) as int) as hour_diff
            FROM PROVIDER p
            JOIN SOURCE s
              ON p.provider_id = s.provider_id
            JOIN DATA_FILE df
              ON s.source_id = df.object_id
            WHERE p.provider_name = :provider_name
            ) a
        WHERE a.rw_cnt = 1
          AND hour_diff > :hour_threshold
    """

    sql_query = text(sql_query)

    df = pd.read_sql(sql_query, MetaEngine, params={'provider_name': provider_name, 'hour_threshold': hour_threshold})

    if df.shape[0]==0:
        return 'Nothing'
    else:
        tableHTML = """
        <head><style>
        p { font-family:Calibri,Arial; font-size: 11px; color: #24220B; } 
        .product { color: #ffffff; font-weight: bold; } 
        .error { background-color: #940000; color: #ffffff; font-weight: bold; } 
        .warning { background-color: #ff9400; font-weight: bold; } 
        th	{ border-width: 1px; border-style: solid; border-color: #94927B; background-color: #9CB6D6; font-family:Calibri,Arial; font-size: 12px; color: #ffffff; } 
        td	{ border-width: 1px; border-style: solid; border-color: #94927B; font-family:Calibri,Arial; font-size: 11px; white-space: nowrap } 
        </style></head> 
        <p style="font-family:Calibri,Arial; font-size: 16px; color: #94927B; font-weight:bold;">Provider File Receipt Report for """ + str(
            provider_name) + """</p>
        <table border="1">
        <tr>
        <th>Expected Feed</th>
        <th>Last File Received</th>
        <th>Date Last Received</th>
        <th>Message</th>
        </tr>
    
        """

        for index, x in df.iterrows():
            tableHTML = tableHTML + '<tr>'

            # Expected Feed
            if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.source_code[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + df.source_code[index]

            tableHTML = tableHTML + '</td>'

            # Filename
            if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.filename[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + df.filename[index]

            tableHTML = tableHTML + '</td>'

            # Received Date
            if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p>'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p>'

            if df.last_received[index] is None:
                tableHTML = tableHTML + 'N/A'
            else:
                tableHTML = tableHTML + df.last_received[index]

            tableHTML = tableHTML + '</td>'

            # Message
            if float(df.rank_num[index]) / 2 == round(df.rank_num[index] / 2):
                tableHTML = tableHTML + '<td bgcolor=#F7E7BD nowrap><p'
            else:
                tableHTML = tableHTML + '<td bgcolor=#FFFFFF nowrap><p'

            tableHTML = tableHTML + ' class=error>File has not been received in over ' + hour_threshold + ' hours!</p>'

            tableHTML = tableHTML + '</td>'

            # End Row
            tableHTML = tableHTML + '</tr>'

        tableHTML = tableHTML + '</table>'

        return tableHTML
