# $Id: opsLoadUtil.py 1418 2019-12-17 17:28:34Z PCLC0\ttran $
#------------------------------------------------------------------------------
#  Name: opsLoadUtil.py
#
#  Objectives: Help you get $h!t done in AWS Snowflake using Python
#
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-06-23    Updated Fixed Stage Load (need column names) in the 
#                          insert into
#                          Changed the archive table extension check
#  C.Palmer  2022-10-25    JIRA-5478 - Use TEMPORARY table for the temporary stage
#                          table for fixed width data, and TRANSIENT tables for
#                          other stage tables
#  C.Palmer  2023-01-06    Update the getCopyViewCreate() 
#                                     getLoadViewCreate() 
#                                     getLoadStaticViewCreate() 
#                                     getPartyViewCreate()
#                          to cast process log id to number
#  C.Palmer  2023-01-17    JIRA 5481 - getStageTableLoad - add try_to_number i
#                          for columns where data type isnt varchar, char, or date
#  Y.Tawk    2023-03-21    Enhance getTableInsertAsSelectAll to allow incremental load
#  Y.Tawk    2023-08-14    Enhance getRecordCount to allow SF input views and incremental load.
#------------------------------------------------------------------------------

import pandas as pd
from sys import exit
from sqlalchemy import text
import datetime
import subprocess


import opsLookupUtil as lkp

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'


# Executes a query properly against the Load DB
def is_empty(string):
    """is_empty checks a string and returns True if the string having value of either 'none', 'n/a', 'na', '', or None
    This is used to account for errors in manual DLF meta data input."""
    if string is None:
        return True
    elif string.strip() == '' or string.strip().lower() == 'none' or string.strip().lower() == 'n/a' or string.strip().lower() == 'na':
        return True
    else:
        return False


def is_true(string):
    """ is_true checks a value of a string, then:
    returns True if the string of value of 'true', 'y', '1' , 'yes'
    returns False if the string of value of 'false', 'n', '0' , 'no'
    This is used to account for various types of DLF meta data manual input."""
    if string is True:
        return True
    elif string is False:
        return False
    elif str(string).lower() == 'true' or str(string).lower() == 'y' or str(string) == '1' or str(string).lower() == 'yes':
        return True
    elif str(string).lower() == 'false' or str(string).lower() == 'n' or str(string) == '0' or str(string).lower() == 'no':
        return False


def clean_none_value(field_name):
    try:
        if field_name is not None:
            if field_name.upper() == 'NONE':
                field_name = 'NONE'

        return field_name
    except Exception as e:
        errorStr = 'ERROR (clean_none_value)' + str(e)
        print(errorStr)
        raise


def execLoadDBQuery(LoadEngine, sqlQuery):
    """execLoadDBQuery executes a query properly against the Load DB via SqlAlchemy"""
    try:
        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if sqlQuery is None:
            print('sqlQuery argument is required')
            exit(InvalidArgsCode)

        LoadConn = LoadEngine.connect()
        result = LoadConn.execute(text(sqlQuery).execution_options(autocommit=True))
        LoadConn.close()
        return result

    except Exception as e:
        errorStr = 'ERROR (execLoadDBQuery)' + str(e)
        print(errorStr)
        raise


def execSubProcess(process_cmd):
    """Executes a sub-process in bash shell"""
    try:

        if process_cmd is None:
            print('process_cmd argument is required')
            exit(InvalidArgsCode)

        cmd = process_cmd.strip()

        sub = subprocess.Popen(cmd, stdout=subprocess.PIPE, shell=True)
#       (sub_out, sub_err) = sub.communicate()
        result = sub.wait()

        return result

    except Exception as e:
        errorStr = 'ERROR (execSubProcess)' + str(e)
        print(errorStr)
        raise


def getStageTableTempCreate(schema_name, stage_table_name):
    """getStageTableTempCreate generates a static fixed-width temp Stage Table with one column to use for fixed width file load workaround in Snowflake"""
    try:

        if schema_name is None:
            print('schema_name argument is required')
            exit(InvalidArgsCode)
        if stage_table_name is None:
            print('stage_table_name argument is required')
            exit(InvalidArgsCode)

        sqlQuery = 'CREATE OR REPLACE TEMPORARY TABLE ' + schema_name + '.' + stage_table_name + '_TMP (full_string VARCHAR(16777216))'

        return sqlQuery

    except Exception as e:
        errorStr = 'ERROR (getStageTableTempCreate)' + str(e)
        print(errorStr)
        raise


def getStageTableTempLoad(schema_name, stage_table_name, landing_directory, stage_filename, split_filename_pattern, header_row_count, null_if, compression_str, file_encoding):
    """getStageTableTempLoad generates a Load statement for temp Stage Table, to use for fixed width file load workaround in Snowflake"""
    try:

        if schema_name is None:
            print('schema_name argument is required')
            exit(InvalidArgsCode)
        if stage_table_name is None:
            print('stage_table_name argument is required')
            exit(InvalidArgsCode)
        if landing_directory is None:
            print('landing_directory argument is required')
            exit(InvalidArgsCode)
        if stage_filename is None:
            print('stage_filename argument is required')
            exit(InvalidArgsCode)
        if header_row_count is None:
            print('header_row_count argument is required')
            exit(InvalidArgsCode)

        if split_filename_pattern:
            tmp_filename = """ PATTERN = '""" + split_filename_pattern + """' """
        else:
            tmp_filename = stage_filename

        # sqlQuery = """
        # COPY INTO """ + schema_name + """.""" + stage_table_name + """_TMP FROM """ + landing_directory + """/""" + tmp_filename + """
        #      FILE_FORMAT = (
        #        TYPE = 'CSV'
        #        COMPRESSION='""" + compression_str + """'
        #        SKIP_HEADER=""" + str(header_row_count) + """
        #        NULL_IF = ('\"\"','')
        #        ESCAPE = NONE
        #        ESCAPE_UNENCLOSED_FIELD = NONE
        #        ERROR_ON_COLUMN_COUNT_MISMATCH = FALSE
        #        FIELD_DELIMITER = NONE
        #        ) ON_ERROR= 'continue'
        # """

        option_sql = """
               TYPE = 'CSV' 
               COMPRESSION='""" + compression_str + """' 
               SKIP_HEADER=""" + str(header_row_count) + """ 
               ESCAPE=NONE 
               ESCAPE_UNENCLOSED_FIELD=NONE 
               ERROR_ON_COLUMN_COUNT_MISMATCH=FALSE 
               FIELD_DELIMITER=NONE """

        if null_if is None:
            option_sql = option_sql + """NULL_IF=('\"\"','',' ') """
        else:
            option_sql = option_sql + """NULL_IF=(""" + null_if + """) """

        if file_encoding:
            option_sql = option_sql + """ENCODING='""" + file_encoding + """' """

        sqlQuery = """
                COPY INTO """ + schema_name + """.""" + stage_table_name + """_TMP FROM """ + landing_directory + """/""" + tmp_filename + """
                     FILE_FORMAT = ( """ + option_sql + """ ) ON_ERROR= 'continue'
                """

        return sqlQuery

    except Exception as e:
        errorStr = 'ERROR (getStageTableTempLoad)' + str(e)
        print(errorStr)
        raise


def getStageTableCreate(MetaEngine, source_id, schema_name, stage_table_name, add_record_id_ind):
    """getStageTableCreate generates a SQL stage table create statement by looking up DLF Meta data table SOURCE_FEED_COLUMN and add_record_id_ind in SOURCE_FEED."""
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if source_id is None:
            print('source_id argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('schema_name argument is required')
            exit(InvalidArgsCode)
        if stage_table_name is None:
            print('stage_table_name argument is required')
            exit(InvalidArgsCode)
        if add_record_id_ind is None:
            print('add_record_id_ind argument is required')
            exit(InvalidArgsCode)

        feed_columns = lkp.getSourceFeedColumnsById(MetaEngine, source_id)

        sqlColumnList = ''

        for index, x in feed_columns.iterrows():
            ordinal_position = feed_columns.ordinal_position[index]
            column_name = feed_columns.column_name[index].lower()
            data_type = feed_columns.data_type[index].lower()
            max_length = feed_columns.max_length[index]
            scale = feed_columns.scale[index]

            if ordinal_position > 1:
                sqlColumnList = sqlColumnList + ', '

            sqlColumnList = sqlColumnList + ' ' + str(column_name) + ' ' + str(data_type)
            if data_type.find('char') > 0:
                sqlColumnList = sqlColumnList + '(' + str(int(max_length)) + ')'
            if data_type == 'decimal':
                sqlColumnList = sqlColumnList + '(' + str(int(max_length)) + ',' + str(int(scale)) + ')'

        if add_record_id_ind == 'Y':
            sqlColumnList = sqlColumnList + ', RECORD_ID number autoincrement start 1 increment 1 '

        sqlCreateTable = 'CREATE OR REPLACE TRANSIENT TABLE ' + schema_name + '.' + stage_table_name + ' (' + sqlColumnList + ')'

        return sqlCreateTable

    except Exception as e:
        errorStr = 'ERROR (getStageTableCreate)' + str(e)
        print(errorStr)
        raise


def getStageTableLoad(MetaEngine, source_id, file_format, schema_name, stage_table_name, split_filename_pattern,
                      stage_filename, landing_directory, text_qualifier, column_delimiter, header_row_count,
                      error_on_column_count_mismatch, on_error, date_format, time_format, timestamp_format, escape_char,
                      escape_unenclosed_field, null_if, trim_space, compression_str, file_encoding, strip_outer_element):
    """getStageTableLoad generates a COPY command to load stage table using the following DLF meta data:
    - SOURCE: source_id
    - DATA_OBJECT: file_format, landing_directory, text_qualifier, column_delimiter, header_row_count, file_encoding
    - SOURCE_FEED: split_filename_pattern, error_on_column_count_mismatch, on_error, date_format, time_format, timestamp_format, escape_char,
                    escape_unenclosed_field, null_if, trim_space, compression_str
    """
    try:

        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if source_id is None:
            print('source_id argument is required')
            exit(InvalidArgsCode)
        if file_format is None:
            print('file_format argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('schema_name argument is required')
            exit(InvalidArgsCode)
        if stage_table_name is None:
            print('stage_table_name argument is required')
            exit(InvalidArgsCode)
        if stage_filename is None:
            print('stage_filename argument is required')
            exit(InvalidArgsCode)
        if landing_directory is None:
            print('landing_directory argument is required')
            exit(InvalidArgsCode)
        if header_row_count is None:
            print('header_row_count argument is required')
            exit(InvalidArgsCode)

        mySqlColumnList = ''
        mySqlColumnList2 = ''
        mySqlLine1 = ''
        mySqlLine2 = ''

        feed_columns = lkp.getSourceFeedColumnsById(MetaEngine, source_id)

        for index,x in feed_columns.iterrows():
            ordinal_position = feed_columns.ordinal_position[index]
            column_name = feed_columns.column_name[index].lower()
            fixed_width_start_position = feed_columns.fixed_width_start_position[index]
            fixed_width_length = feed_columns.fixed_width_length[index]
            data_type = feed_columns.data_type[index].lower()

            if ordinal_position > 1:
                #mySqlLine1 = mySqlLine1 + ', '
                mySqlColumnList = mySqlColumnList +  ', '
                mySqlColumnList2 = mySqlColumnList2 +  ', '

            #mySqlLine1 = mySqlLine1 + column_name

            if file_format == 'FIXED':
                if (not fixed_width_start_position) or (not fixed_width_length):
                    exit('ERROR: Fixed Width Requires Configuration')

                if (data_type == 'varchar') or (data_type == 'char') or (data_type == 'date'):
                    mySqlColumnList = mySqlColumnList + " rtrim(substr($1," + str(fixed_width_start_position) + "," + str(fixed_width_length) + "))"
                else:
                    mySqlColumnList = mySqlColumnList + " try_to_number(rtrim(substr($1," + str(fixed_width_start_position) + "," + str(fixed_width_length) + ")))"

            else:
                mySqlColumnList = mySqlColumnList + ' $' + str(ordinal_position)

            mySqlColumnList2 = mySqlColumnList2 + " " + column_name

        mySqlLine1 = 'COPY INTO ' + schema_name + '.' + stage_table_name + ' '

        if split_filename_pattern:
            tmp_filename = """ PATTERN = '""" + split_filename_pattern + """' """
        else:
            tmp_filename = stage_filename

        if file_format != 'FIXED':
            mySqlLine2 = '( ' + mySqlColumnList2 + ' )'
            mySqlLine2 = mySqlLine2 + '  FROM ' + landing_directory + '/' + tmp_filename

        if file_format == 'XML':
            mySqlLine3 = """FILE_FORMAT = (TYPE = 'XML' STRIP_OUTER_ELEMENT = """ + strip_outer_element + """ """

        else:
            mySqlLine3 = """FILE_FORMAT = (TYPE = 'CSV' """
            
        mySqlLine3 = mySqlLine3 + """COMPRESSION='""" + compression_str + """' """

        if not is_empty(text_qualifier):
            mySqlLine3 = mySqlLine3 + """FIELD_OPTIONALLY_ENCLOSED_BY='""" + text_qualifier + """' """

        if not is_empty(column_delimiter):
            mySqlLine3 = mySqlLine3 + """FIELD_DELIMITER='""" + str(column_delimiter) + """' """
        else:
            mySqlLine3 = mySqlLine3 + 'FIELD_DELIMITER=NONE '

        if header_row_count > 0:
            mySqlLine3 = mySqlLine3 + "SKIP_HEADER=" + str(header_row_count) + " "

        if null_if is None:
            mySqlLine3 = mySqlLine3 + "NULL_IF=('\"\"','',' ') "
        else:
            mySqlLine3 = mySqlLine3 + "NULL_IF=(" + null_if + ") "

        if escape_char:
            mySqlLine3 = mySqlLine3 + "ESCAPE='" + escape_char + "' "

        if escape_unenclosed_field:
            mySqlLine3 = mySqlLine3 + "ESCAPE_UNENCLOSED_FIELD ='" + escape_unenclosed_field + "' "

        if trim_space:
            mySqlLine3 = mySqlLine3 + "TRIM_SPACE=" + trim_space + " "

        if file_encoding:
            mySqlLine3 = mySqlLine3 + "ENCODING='" + file_encoding + "' "

        mySqlLine3 = mySqlLine3 + "DATE_FORMAT='" + date_format + "' "
        mySqlLine3 = mySqlLine3 + "TIME_FORMAT='" + time_format + "' "
        mySqlLine3 = mySqlLine3 + "TIMESTAMP_FORMAT='" + timestamp_format + "' "
        mySqlLine3 = mySqlLine3 + "ERROR_ON_COLUMN_COUNT_MISMATCH=" + error_on_column_count_mismatch + " ) ON_ERROR= '" + on_error + "'"

        if file_format == 'FIXED':
            #mySqlFull = 'INSERT INTO ' + schema_name + '.' + stage_table_name + \
            #            ' SELECT ' + mySqlColumnList + ' FROM ' + schema_name + \
            #            '.' + stage_table_name + '_TMP'
            mySqlFull = 'INSERT INTO ' + schema_name + '.' + stage_table_name + \
                        ' ( ' + mySqlColumnList2 + \
                        ') SELECT ' + mySqlColumnList + ' FROM ' + schema_name + \
                        '.' + stage_table_name + '_TMP'
        else:
            mySqlFull = mySqlLine1 + ' ' + mySqlLine2 + ' ' + mySqlLine3

        return mySqlFull

    except Exception as e:
        errorStr = 'ERROR (getStageTableLoad)' + str(e)
        print(errorStr)
        raise


def getBadRecords(LoadEngine, stage_table_name):
    """getBadRecords creates the error stage table if there's any error in the given Snowflake data load"""
    try:

        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if stage_table_name is None:
            print('stage_table_name argument is required')
            exit(InvalidArgsCode)

        sqlQuery = """
        SELECT COUNT(*) as partial_cnt
        FROM information_schema.load_history
        WHERE table_name = :stage_table_name
        AND (status = 'PARTIALLY_LOADED' OR status = 'LOAD_ERROR')
        """
        sqlQuery = text(sqlQuery)
        result = pd.read_sql(sqlQuery, LoadEngine, params={'stage_table_name': stage_table_name})

        if result.partial_cnt[0] > 0:
            sqlQuery = """
            CREATE OR REPLACE TRANSIENT TABLE """ + stage_table_name + """_ERROR AS 
            SELECT *
            FROM TABLE(VALIDATE(""" + stage_table_name + """, job_id=>'_last'))
            """
            sqlQuery = text(sqlQuery)
            LoadConn = LoadEngine.connect()
            LoadConn.execute(sqlQuery)
            LoadConn.close()

        result = result.partial_cnt[0]
        return result

    except Exception as e:
        errorStr = 'ERROR (getBadRecords)' + str(e)
        print(errorStr)
        raise



def getLoadHistory(LoadEngine, stage_table_name):
    """getLoadHistory gathers the Load History statistics for a table in Snowflake"""
    try:

        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if stage_table_name is None:
            print('stage_table_name argument is required')
            exit(InvalidArgsCode)

        sqlQuery = """
        SELECT SUM(ROW_COUNT) as inserted_rows,  
               SUM(ROW_PARSED) as file_rows,
               SUM(ROW_PARSED)-SUM(ROW_COUNT) as error_row_count,
               MAX(STATUS) as load_status,
               CASE WHEN MAX(STATUS) = 'LOAD_FAILED' THEN 'Error' ELSE 'Staged' END as file_status,
               CASE WHEN MAX(STATUS) = 'LOAD_FAILED' THEN 'Failed' ELSE 'Completed' END as process_status
        FROM INFORMATION_SCHEMA.LOAD_HISTORY
        WHERE TABLE_NAME = :stage_table_name
        GROUP BY TABLE_NAME
        """

        sqlQuery = text(sqlQuery)
        result = pd.read_sql(sqlQuery, LoadEngine, params={'stage_table_name': stage_table_name})

        return result

    except Exception as e:
        errorStr = 'ERROR (getLoadHistory)' + str(e)
        print(errorStr)
        raise


# Executes a Drop Table Statement
def execTableDrop(LoadEngine, schema_name, table_name):
    """execTableDrop executes a Drop Table Statement"""
    try:

        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('table_name argument is required')
            exit(InvalidArgsCode)

        sqlQuery = """

        DROP TABLE IF EXISTS """ + schema_name + """.""" + table_name + """

        """

        result = execLoadDBQuery(LoadEngine, sqlQuery)

        return result

    except Exception as e:
        errorStr = 'ERROR (execTableDrop)' + str(e)
        print(errorStr)
        raise


def execViewDrop(LoadEngine, schema_name, view_name):
    """execViewDrop executes a Drop View Statement"""
    try:

        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('schema_name argument is required')
            exit(InvalidArgsCode)
        if view_name is None:
            print('table_name argument is required')
            exit(InvalidArgsCode)

        sqlQuery = """

        DROP VIEW IF EXISTS """ + schema_name + """.""" + view_name + """

        """

        result = execLoadDBQuery(LoadEngine, sqlQuery)

        return result

    except Exception as e:
        errorStr = 'ERROR (execViewDrop)' + str(e)
        print(errorStr)
        raise


# Creates Party View with Process Logs
def getPartyViewCreate(schema_name, table_append, process_log_id, view_name, party_view='VW__PARTY_CR_INC'):
    """getPartyViewCreate returns a sql query that would be used in run_party_load module to create VW_PARTY_CR_TMP view with process log"""
    try:
        sqlQuery = """
        CREATE OR REPLACE VIEW """ + schema_name + """.""" + view_name + """ AS
        SELECT *, CAST(""" + process_log_id + """ as NUMBER) as create_process_log_id, CAST(""" + process_log_id + """ as NUMBER) as update_process_log_id
        FROM """ + schema_name + """.""" + party_view + table_append + """;
        """

        return sqlQuery

    except Exception as e:
        errorStr = 'ERROR (getPartyViewCreate)' + str(e)
        print(errorStr)
        raise


# Creates Party Table
def getPartyTableCreate(schema_name, view_name, table_name):
    """getPartyTableCreate returns a sql query that would be used in run_party_load module to create stg.PARTY_CR_NNNNNN table from VW_PARTY_CR_TMP"""
    try:
        sqlQuery = """
        CREATE OR REPLACE TABLE """ + schema_name + """.""" + table_name + """ AS
        SELECT *
        FROM """ + schema_name + """.""" + view_name + """;
        """

        return sqlQuery

    except Exception as e:
        errorStr = 'ERROR (getPartyTableCreate)' + str(e)
        print(errorStr)
        raise


# Archives a Table
def getCreateTableAsAll(new_schema, new_table_name, old_schema, from_table_name):
    """getCreateTableAsAll returns a sql query to copy a table"""
    try:
        sqlQuery = """       
        CREATE OR REPLACE TABLE """ + new_schema + """.""" + new_table_name + """ as
        SELECT * FROM """ + old_schema + """.""" + from_table_name + """
        """

        return sqlQuery

    except Exception as e:
        errorStr = 'ERROR (getCreateTableAsAll)' + str(e)
        print(errorStr)
        raise


# Creates Party Table
def getCreateTableAsEmpty(schema_name, new_table_name, from_table_name):
    """getCreateTableAsAll returns a sql query to create/re-create an empty table from the source table"""
    try:
        sqlQuery = """
            CREATE OR REPLACE TABLE """ + schema_name + """.""" + new_table_name + """ as
            SELECT * FROM """ + schema_name + """.""" + from_table_name + """
            LIMIT 0;

            """

        return sqlQuery

    except Exception as e:
        errorStr = 'ERROR (getCreateTableAsEmpty)' + str(e)
        print(errorStr)
        raise


# Creates Standard Archive Table Name
def getTableArchive(table_name):
    """getTableArchive returns a standard Archive Table Name"""
    try:
        archive_table_name = table_name + '_' + datetime.date.today().strftime("%Y") + datetime.date.today().strftime(
            "%m") + datetime.date.today().strftime("%d") + datetime.datetime.today().strftime(
            "%H") + datetime.datetime.today().strftime("%M")

        return archive_table_name

    except Exception as e:
        errorStr = 'ERROR (getTableArchive)' + str(e)
        print(errorStr)
        raise


# Renames a Table
def getRenameTable(schema_name, old_table_name, new_table_name):
    """getRenameTable returns sql query to rename the given table"""
    try:
        sqlQuery = """

        ALTER TABLE IF EXISTS """ + schema_name + """.""" + old_table_name + """
        RENAME TO """ + schema_name + """.""" + new_table_name + """

        """

        return sqlQuery

    except Exception as e:
        errorStr = 'ERROR (getRenameTable)' + str(e)
        print(errorStr)
        raise


# Gets Column Information from Object
def getObjectColumns(LoadEngine, schema_name, object_name):
    """getObjectColumns returns a dataframe of columns for the given data object (table/view) with the addition of column_name_upper attribute that contains the uppercase values of all columns"""
    try:
        sqlQuery = """

                SELECT ordinal_position,table_schema, table_name, column_name, data_type
                FROM INFORMATION_SCHEMA.COLUMNS 
                WHERE TABLE_NAME  ='""" + object_name.upper() + """' 
                  AND TABLE_SCHEMA ='""" + schema_name.upper() + """'
                ORDER BY ORDINAL_POSITION
                
                """

        object_columns = pd.read_sql(sqlQuery, LoadEngine)
        object_columns['column_name_upper'] = object_columns.column_name.str.upper()  # add python upper conversion

        return object_columns

    except Exception as e:
        errorStr = 'ERROR (getRenameTable)' + str(e)
        print(errorStr)
        raise


# Creates the Load Table View
def getLoadViewCreate(build_cols, cr_ind, stg_schema, tgt_schema, source_object_name, view_name, process_log_id,
                      natural_key):
    try:

        select_sql = ''
        from_sql = ' FROM ' + stg_schema + '.' + source_object_name + ' stg '

        for index, x in build_cols.iterrows():
            # add party keys, if cr_ind=Y
            if str(build_cols.column_name_tgt[index]).lower() == 'indiv_key' and cr_ind == 'Y':
                select_sql = select_sql + """
                                                , c.indiv_key as indiv_key
                """
            elif str(build_cols.column_name_tgt[index]).lower() == 'cr_indiv_key' and cr_ind == 'Y':
                select_sql = select_sql + """
                                                ,c.cr_indiv_key as cr_indiv_key """
            elif str(build_cols.column_name_tgt[index]).lower() == 'cr_addr_key' and cr_ind == 'Y':
                select_sql = select_sql + """
                                                , c.cr_addr_key as cr_addr_key
                """
            elif str(build_cols.column_name_tgt[index]).lower() == 'cr_household_key' and cr_ind == 'Y':
                select_sql = select_sql + """
                                                , c.cr_household_key as cr_household_key
                """

            # check override first (note: column_name is override column_name)
            elif str(build_cols.column_name_tgt[index]).lower() == str(build_cols.column_name[index]).lower():
                select_sql = select_sql + """
                                                , """ + build_cols.transformation_sql[index] + ' as ' + \
                             build_cols.column_name_tgt[index].lower()

            # add framework fields
            elif str(build_cols.column_name_tgt[index]).lower() == 'create_process_log_id':
                select_sql = select_sql + """
                                                , CAST(""" + str(process_log_id) + """ as number) as create_process_log_id
                """
            elif str(build_cols.column_name_tgt[index]).lower() == 'update_process_log_id':
                select_sql = select_sql + """
                                                , CAST(""" + str(process_log_id) + """ as number) as update_process_log_id
                """
            # use stage if found
            elif str(build_cols.column_name_tgt[index]).lower() == str(build_cols.column_name_stg[index]).lower():
                select_sql = select_sql + """
                                                , stg.""" + build_cols.column_name_stg[index]


            else:  # this column is neither in meta nor staging, cast a NULL for the field
                select_sql = select_sql + """
                                                , CAST(NULL as """ + build_cols.data_type_tgt[index] + """) as """ + build_cols.column_name_tgt[index]

        if cr_ind == 'Y':
            from_sql = from_sql + """ 
            LEFT JOIN """ + stg_schema + """.VW_PARTY_CR_BATCH c 
            ON  c.FILE_ID = stg.FILE_ID 
            AND c.RECORD_ID = stg.RECORD_ID 
            AND c.CR_CDI_CREATED_RECORD_FLAG = 'N'
            """

        # add the check of Natural key not NULL
        sqlQuery = """SELECT """ + select_sql.strip()[1:] + """ 
                """ + from_sql

        if is_empty(natural_key) is False:
            natural_key = natural_key.strip().rstrip(',').strip()
            natural_key_list = [key.strip() for key in natural_key.split(',')]

            # prep the natural key NOT NULL condition
            natural_key_sql = " IS NOT NULL AND ".join(natural_key_list)
            natural_key_sql = natural_key_sql + " IS NOT NULL "

            # add into from_sql
            sqlQuery = """
                    SELECT mstage.* FROM (""" + sqlQuery + """) mstage
                    WHERE """ + natural_key_sql + """;"""
        else:
            sqlQuery = sqlQuery + """;"""

        sqlQuery = """
                    CREATE OR REPLACE VIEW """ + stg_schema + """.""" + view_name + """ AS
                    """ + sqlQuery

        return sqlQuery

    except Exception as e:
        errorStr = 'ERROR (getLoadViewCreate)' + str(e)
        print(errorStr)
        raise


# Creates the Load Table View
def getCopyViewCreate(vw_cols, stg_schema, source_object_name, view_name, process_log_id):
    try:

        select_sql = ''
        from_sql = ' FROM ' + stg_schema + '.' + source_object_name + ' stg '

        for index, x in vw_cols.iterrows():
            select_sql = select_sql + """
                                        ,stg.""" + vw_cols.column_name_upper[index]

        select_sql = select_sql + ', CAST(' + str(process_log_id) + ' as NUMBER) as create_process_log_id'
        select_sql = select_sql + ', CAST(' + str(process_log_id) + ' as NUMBER) as update_process_log_id'

        sqlQuery = """
                        CREATE OR REPLACE VIEW """ + stg_schema + """.""" + view_name + """ AS
                        SELECT """ + select_sql.strip()[1:] + """ 
        """ + from_sql + """;"""

        return sqlQuery

    except Exception as e:
        errorStr = 'ERROR (getCopyViewCreate)' + str(e)
        print(errorStr)
        raise


# Creates the Static View
def getLoadStaticViewCreate(stg_schema, view_name, process_log_id, static_view_sql):
    try:
        sqlQuery = """  CREATE OR REPLACE VIEW """ + stg_schema + """.""" + view_name + """ AS
        SELECT stg.*
        , CAST(""" + str(process_log_id) + """ as NUMBER) as create_process_log_id 
        , CAST(""" + str(process_log_id) + """ as NUMBER) as update_process_log_id
        FROM ( """ + str(static_view_sql) + """ ) stg; """

        return sqlQuery

    except Exception as e:
        errorStr = 'ERROR (getLoadStaticViewCreate)' + str(e)
        print(errorStr)
        raise


def getTableInsertAsSelectAll(MetaEngine, source_id, tgt_database, tgt_schema, tgt_table, src_database, src_schema, src_table, input_sql, last_pull_date):
    """getTableInsertAsSelectAll returns a sql query that do insert statement as select * from a source table or source view.
    The source view columns order must match the target"""
    try:
        if MetaEngine is None:
            print('MetaEngine argument is required')
            exit(InvalidArgsCode)
        if source_id is None:
            print('source_id argument is required')
            exit(InvalidArgsCode)
        if src_database is None:
            print('src_database argument is required')
            exit(InvalidArgsCode)
        if src_schema is None:
            print('src_schema argument is required')
            exit(InvalidArgsCode)
        if src_table is None:
            print('src_table argument is required')
            exit(InvalidArgsCode)
        if tgt_database is None:
            print('tgt_database argument is required')
            exit(InvalidArgsCode)
        if tgt_schema is None:
            print('tgt_schema argument is required')
            exit(InvalidArgsCode)
        if tgt_table is None:
            print('tgt_table argument is required')
            exit(InvalidArgsCode)
        if last_pull_date is not None and input_sql is None:
            print('input_sql is required when last_pull_date is provided')
            exit(InvalidArgsCode)

        mySqlColumnList = ''
        feed_columns = lkp.getSourceFeedColumnsById(MetaEngine, source_id)

        for index,x in feed_columns.iterrows():
            ordinal_position = feed_columns.ordinal_position[index]
            column_name = feed_columns.column_name[index].lower()
            
            if ordinal_position > 1:
                mySqlColumnList = mySqlColumnList +  ', '
            
            mySqlColumnList = mySqlColumnList + " " + column_name



        sqlQuery = """INSERT INTO """ + tgt_database + """.""" + tgt_schema + """.""" + tgt_table + """ ( """ + mySqlColumnList + """ ) """ + """
        SELECT * FROM """ + src_database + """.""" + src_schema + """.""" + src_table

        ##YT20230321
        if last_pull_date != '' and last_pull_date is not None:
            input_sql = input_sql.replace('$date_value$', f'\'' + last_pull_date + '\'')
            sqlQuery += '\n' + input_sql
        ##YT20230321
        return sqlQuery

    except Exception as e:
        errorStr = 'ERROR (getTableInsertAsSelectAll)' + str(e)
        print(errorStr)
        raise



# ----------------------
#  DMC Calls
# ----------------------

def getCopyDMCCmd(dmc_path, tgt_db, tgt_user, tgt_account, schema, warehouse, stg_schema, view_name, tgt_schema,
                  table_name):
    try:

        os_cmd = 'python ' + dmc_path + '/create_table_from_object.py '
        if is_empty(tgt_db) is False:
            os_cmd = os_cmd + '--db ' + tgt_db + ' '
        if is_empty(tgt_user) is False:
            os_cmd = os_cmd + '--db-user ' + tgt_user + ' '
        if is_empty(table_name) is False:
            if is_empty(tgt_schema) is False:
                os_cmd = os_cmd + '--table-name ' + tgt_schema + '.' + table_name + ' '
            else:
                os_cmd = os_cmd + '--table-name ' + table_name + ' '
        if is_empty(view_name) is False:
            if is_empty(stg_schema) is False:
                os_cmd = os_cmd + '--view-name ' + stg_schema + '.' + view_name + ' '
            else:
                os_cmd = os_cmd + '--view-name ' + view_name + ' '
        if is_empty(tgt_account) is False:
            os_cmd = os_cmd + '--account ' + tgt_account + ' '
        if is_empty(schema) is False:
            os_cmd = os_cmd + '--schema ' + schema + ' '
        if is_empty(warehouse) is False:
            os_cmd = os_cmd + '--warehouse ' + warehouse + ' '
        os_cmd = os_cmd + '--debug Y'

        return os_cmd

    except Exception as e:
        errorStr = 'ERROR (getCopyDMCCmd)' + str(e)
        print(errorStr)
        raise


def getDimensionDMCCmd(dmc_path, tgt_db, tgt_user, tgt_account, warehouse, tgt_schema, table_name, meta_host,
                       replace_existing, full_refresh_ind, source_data_2_best, natural_key, generate_surr_key_ind,
                       surrogate_key, partition_by_cols, order_by_cols, id_change_table, indiv_id_change_col,
                       add_id_change_col, house_id_change_col, meta_db, batch_table, retain_col_list, drop_stg_tables):
    try:

        os_cmd = 'python ' + dmc_path + '/snow_dim_besting.py '
        if is_empty(tgt_db) is False:
            os_cmd = os_cmd + '--db ' + tgt_db + ' '
        if is_empty(tgt_user) is False:
            os_cmd = os_cmd + '--db-user ' + tgt_user + ' '
        if is_empty(tgt_account) is False:
            os_cmd = os_cmd + '--account ' + tgt_account + ' '
        if is_empty(tgt_schema) is False:
            os_cmd = os_cmd + '--schema ' + tgt_schema + ' '
        if is_empty(warehouse) is False:
            os_cmd = os_cmd + '--warehouse ' + warehouse + ' '
        if is_empty(meta_host) is False:
            os_cmd = os_cmd + '--meta_host ' + meta_host + ' '
        if is_empty(table_name) is False:
            if is_empty(tgt_schema) is False:
                os_cmd = os_cmd + '--table-name ' + tgt_schema + '.' + table_name + ' '
            else:
                os_cmd = os_cmd + '--table-name ' + table_name + ' '
        if is_empty(replace_existing) is False:
            os_cmd = os_cmd + '--replace_existing ' + replace_existing + ' '
        if is_empty(full_refresh_ind) is False:
            os_cmd = os_cmd + '--truncate ' + full_refresh_ind + ' '
        if is_empty(source_data_2_best) is False:
            os_cmd = os_cmd + '--source_data_2_best ' + source_data_2_best + ' '
        if is_empty(natural_key) is False:
            os_cmd = os_cmd + '--natural_key "' + natural_key + '" '
        if is_empty(generate_surr_key_ind) is False:
            os_cmd = os_cmd + '--generate_surr_key ' + generate_surr_key_ind + ' '
        if is_empty(surrogate_key) is False:
            os_cmd = os_cmd + '--surrogate_key ' + surrogate_key + ' '
        if is_empty(partition_by_cols) is False:
            os_cmd = os_cmd + '--partition_by_cols "' + partition_by_cols + '" '
        if is_empty(order_by_cols) is False:
            os_cmd = os_cmd + '--order_by_cols "' + order_by_cols + '" '
        if is_empty(id_change_table) is False:
            os_cmd = os_cmd + '--id_change_table ' + id_change_table + ' '
        if is_empty(indiv_id_change_col) is False:
            os_cmd = os_cmd + '--indiv_id_change_col ' + indiv_id_change_col + ' '
        if is_empty(add_id_change_col) is False:
            os_cmd = os_cmd + '--add_id_change_col ' + add_id_change_col + ' '
        if is_empty(house_id_change_col) is False:
            os_cmd = os_cmd + '--house_id_change_col ' + house_id_change_col + ' '
        if is_empty(meta_db) is False:
            os_cmd = os_cmd + '--batch_db ' + meta_db + ' '
        if is_empty(batch_table) is False:
            os_cmd = os_cmd + '--batch_table ' + batch_table + ' '
        if is_empty(retain_col_list) is False:
            os_cmd = os_cmd + '--retain_col_list ' + retain_col_list + ' '
        if is_empty(drop_stg_tables) is False:
            os_cmd = os_cmd + '--drop_stg_tables ' + drop_stg_tables + ' '
        os_cmd = os_cmd + '--debug Y'

        return os_cmd

    except Exception as e:
        errorStr = 'ERROR (getDimensionDMCCmd)' + str(e)
        print(errorStr)
        raise


def getTransactionDMCCmd(dmc_path, tgt_db, tgt_user, tgt_account, schema, warehouse, tgt_schema, table_name,
                         natural_key, check_existing):
    try:

        os_cmd = 'python ' + dmc_path + '/load_basetbl_using_stg_snow.py '
        if is_empty(tgt_db) is False:
            os_cmd = os_cmd + '--db ' + tgt_db + ' '
        if is_empty(tgt_user) is False:
            os_cmd = os_cmd + '--db-user ' + tgt_user + ' '
        if is_empty(tgt_account) is False:
            os_cmd = os_cmd + '--account ' + tgt_account + ' '
        if is_empty(schema) is False:
            os_cmd = os_cmd + '--schema ' + schema + ' '
        if is_empty(warehouse) is False:
            os_cmd = os_cmd + '--warehouse ' + warehouse + ' '
        if is_empty(table_name) is False:
            if is_empty(tgt_schema) is False:
                os_cmd = os_cmd + '--table-name ' + tgt_schema + '.' + table_name + ' '
            else:
                os_cmd = os_cmd + '--table-name ' + table_name + ' '
        if is_empty(natural_key) is False:
            os_cmd = os_cmd + '--keys "' + natural_key + '" '
        if is_empty(check_existing) is False:
            os_cmd = os_cmd + '--check_existing "' + check_existing + '" '
        os_cmd = os_cmd + '--debug Y'

        return os_cmd

    except Exception as e:
        errorStr = 'ERROR (getDimensionDMCCmd)' + str(e)
        print(errorStr)
        raise


# ----------------------
#  Statistics
# ----------------------

def getTableStats(LoadEngine, schema_name, object_name, process_log_id):
    try:

        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('schema_name argument is required')
            exit(InvalidArgsCode)
        if object_name is None:
            print('object_name argument is required')
            exit(InvalidArgsCode)
        if process_log_id is None:
            process_log_id = 0

        select_sql = """
            SELECT  COUNT(*) as table_cnt, 
                    SUM(CASE WHEN CREATE_PROCESS_LOG_ID = """ + str(process_log_id) + """ THEN 1 ELSE 0 END) as insert_cnt, 
                    SUM(CASE WHEN UPDATE_PROCESS_LOG_ID <> CREATE_PROCESS_LOG_ID AND UPDATE_PROCESS_LOG_ID = """ + str(process_log_id) + """ THEN 1 ELSE 0 END) as update_cnt
            FROM """ + schema_name + """.""" + object_name + """         
            """

        resultSet = pd.read_sql(select_sql, LoadEngine)
        return resultSet

    except Exception as e:
        errorStr = 'ERROR (getTableStats)' + str(e)
        print(errorStr)
        raise

def getMaxLoadDate(LoadEngine, schema_name=None, object_name=None, column_name=None):
    """
    getMaxLoadDate returns max load date

    Args:
       LoadEngine (object, required):  The handle for the database connection
       schema_name (str, required):  The schema name string
       object_name (str, required):  The table or view name string
       column_name (str, required):  the column name used 

    Returns:
        a number

    Raises:
       raises hell if things do not work

    """
    try:

        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None or object_name is None or column_name is None:
            print('missing argument')
            exit(InvalidArgsCode)

        select_sql = "select MAX (" + column_name + ") as max_load_date from " + str(schema_name) + "." + str(object_name)

        resultSet = pd.read_sql(select_sql, LoadEngine)
        
        max_load_date = resultSet.iloc[0].head(1).values[0]
        if max_load_date is not None:
            max_load_date = pd.Timestamp (max_load_date).strftime('%m/%d/%Y %X')
        return max_load_date

    except Exception as e:
        errorStr = 'ERROR (getMaxLoadDate)' + str(e)
        print(errorStr)
        raise

def getRecordCount(LoadEngine, schema_name=None, object_name=None, sqlquery=None, database_name=None, input_sql=None, last_pull_date=None):
    """
    getRecordCount returns a number which is the results of a count(*) on arguments sent in

    Args:
       LoadEngine (object, required):  The handle for the redshift connection
       schema_name (str, optional):  The schema name string
       object_name (str, optional):  The table or view name string
       sqlquery (str, optional):  an actual sql statement or command, be mindful of single quotes and test often

    Returns:
        a number

    Raises:
       raises hell if things do not work

    """
    try:

        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None and object_name is None and sqlquery is None:
            print('missing argument')
            exit(InvalidArgsCode)
        if last_pull_date is not None and input_sql is None:
            print('input_sql is required when last_pull_date is provided')
            exit(InvalidArgsCode)

        if sqlquery is not None:
            select_sql = "select count(*) as record_count from ( " + str(sqlquery) + " )"
        else:
            schema_name = database_name + '.' + schema_name if database_name is not None else schema_name
            select_sql = "select count(*) as record_count from " + str(schema_name) + "." + str(object_name)

        ##YT20230814
        if last_pull_date != '' and last_pull_date is not None:
            input_sql = input_sql.replace('$date_value$', f'\'' + last_pull_date + '\'')
            select_sql += '\n' + input_sql
        ##YT20230814
        
        resultSet = pd.read_sql(select_sql, LoadEngine)
        record_count = resultSet.iloc[0].head(1).values[0]
        return record_count

    except Exception as e:
        errorStr = 'ERROR (getRecordCount)' + str(e)
        print(errorStr)
        raise


# ----------------------
#  Purge Options
# ----------------------
def checkPurgeCondition(LoadEngine, compared_date, duration, duration_type):
    """
    CheckPurgeCondition compares the compared_date and the current date and returns True if the gap is within the specified period, e.g. 3 month, 90 day, etc)
    Args:
       LoadEngine (object, required):  The handle for the Snowflake connection
       compared_date(date, required): The date to be compared, ex: 2018-01-01
       duration (int, required): Numeric value of the duration to be checked, used in conjuction with duration_type
       duration_type (str, required): Duration_type from Snowflake. Valid values include: year, month, day, week, quarter, hour, minute, or second.'

    Returns:
        True/False

    Raises:
       raises hell if things do not work

    """

    try:
        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if duration_type is None:
            print('duration_type argument is required')
            exit(InvalidArgsCode)
        if duration_type.lower() not in ['year', 'month', 'day', 'week', 'quarter', 'hour', 'minute', 'second']:
            print('duration_type is not a valid duration_type from Snowflake.  Valid types include: year, month, day, week, quarter, hour, minute, or second.')
            exit(InvalidArgsCode)
        if duration is None:
            print('duration argument is required')
            exit(InvalidArgsCode)

        sqlQuery = "SELECT CASE WHEN DATEADD(" + duration_type + ", " + str(duration) + ", '" + str(
            compared_date) + "') < CURRENT_DATE() THEN 1 ELSE 0 END AS res"
        result = pd.read_sql(sqlQuery, LoadEngine)
        ret_value = result.res[0]

        if ret_value == 1:
            return True
        else:
            return False

    except Exception as e:
        errorStr = 'ERROR (checkPurgeCondition)' + str(e)
        print(errorStr)
        raise


def getPurgeTargetDelete(LoadEngine, schema_name, table_name, date_column, duration_type, duration):
    """
        getPurgeTargetDelete returns a sql statement that deletes records whose date_column values are of older than the checking period(specified by duration+ duration_type)
        Args:
           LoadEngine (object, required):  The handle for the Snowflake connection
           schema_name (str, required):  The schema name string
           table_name (str, required):  The table name string
           date_column (str, required):  The column name string that contains date values to be checked
           duration (int, required): Numeric value of the duration to be checked, used in conjuction with duration_type
           duration_type (str, required): Duration_type from Snowflake. Valid values include: year, month, day, week, quarter, hour, minute, or second.'

        Returns:
            sql query

        Raises:
           raises hell if things do not work

        """
    try:
        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('table_name argument is required')
            exit(InvalidArgsCode)
        if date_column is None:
            print('date_column argument is required')
            exit(InvalidArgsCode)
        if duration_type is None:
            print('duration_type argument is required')
            exit(InvalidArgsCode)
        if duration_type.lower() not in ['year', 'month', 'day', 'week', 'quarter', 'hour', 'minute', 'second']:
            print('duration_type is not a valid duration_type from Snowflake.  Valid types include: year, month, day, week, quarter, hour, minute, or second.')
            exit(InvalidArgsCode)
        if duration is None:
            print('duration argument is required')
            exit(InvalidArgsCode)

        sqlQuery = 'DELETE FROM ' + schema_name + '.' + table_name + ' WHERE DATEADD(' + duration_type + ', ' + str(
            duration) + ', ' + date_column + ') < CURRENT_DATE();'

        return sqlQuery

    except Exception as e:
        errorStr = 'ERROR (getPurgeTargetDelete)' + str(e)
        print(errorStr)
        raise


def getPurgeTargetTruncate(LoadEngine, schema_name, table_name, date_column, duration_type, duration):
    """Process: Purge
        getPurgeTargetTruncate checks the purge condition then returns a sql truncate sql statement & the original record_count if the purge condition is satisfied.
        The purge condition is specified by whether the max value from date_column is older than the checking period(specified by duration+ duration_type)

        Args:
           LoadEngine (object, required):  The handle for the Snowflake connection
           schema_name (str, required):  The schema name string
           table_name (str, required):  The table name string
           date_column (str, required):  The column name string that contains date values to be checked
           duration (int, required): Numeric value of the duration to be checked, used in conjuction with duration_type
           duration_type (str, required): Duration_type from Snowflake. Valid values include: year, month, day, week, quarter, hour, minute, or second.'

        Returns:
            a dictionary of
             {'msg': confirm/warning messages,
             'record_count': table record count before truncated,
             'sql': truncate sql}
    """
    try:
        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('table_name argument is required')
            exit(InvalidArgsCode)
        if date_column is None:
            print('date_column argument is required')
            exit(InvalidArgsCode)
        if duration_type is None:
            print('duration_type argument is required')
            exit(InvalidArgsCode)
        if duration_type.lower() not in ['year', 'month', 'day', 'week', 'quarter', 'hour', 'minute', 'second']:
            print('duration_type is not a valid duration_type from Snowflake.  Valid types include: year, month, day, week, quarter, hour, minute, or second.')
            exit(InvalidArgsCode)
        if duration is None:
            print('duration argument is required')
            exit(InvalidArgsCode)

        record_count = 0

        sqlQuery = 'SELECT MAX(' + date_column + ') as max_value FROM ' + schema_name + '.' + table_name
        result = pd.read_sql(sqlQuery, LoadEngine)
        max_date_value = result.max_value[0]

        if max_date_value is not None:
            # if purge condition is satisfied, do truncate
            if checkPurgeCondition(LoadEngine, max_date_value, duration, duration_type):
                # capture records count before truncating
                record_count = getRecordCount(LoadEngine, schema_name, table_name, None)
                # do truncate
                sqlQuery = 'TRUNCATE TABLE IF EXISTS ' + schema_name + '.' + table_name + ';'
                # set msg
                msg = schema_name + '.' + table_name + ' is truncated'
            else:
                msg = 'Conditions are not satisfied. ' + schema_name + '.' + table_name + ' is not truncated'
        else:
            sqlQuery = ''
            msg = 'No data found in column: ' + date_column + '. ' + schema_name + '.' + table_name + ' is not truncated'

        result = {'msg': msg, 'record_count': record_count, 'sql': sqlQuery}
        return result
    except Exception as e:
        errorStr = 'ERROR (getPurgeTargetDelete)' + str(e)
        print(errorStr)
        raise


def getPurgeTargetDropArchive(LoadEngine, schema_name, table_name, duration_type, duration):
    """Process: Purge
        getPurgeTargetDropArchive checks the purge condition then returns a list of drop sql statements for the archived tables whose date values on names satisfy the purge condition.
        The purge condition is specified by whether parsed date from table name is older than the checking period(specified by duration+ duration_type)

    Args:
       LoadEngine (object, required):  The handle for the Snowflake connection
       schema_name (str, required):  The schema name string
       table_name (str, required):  The table name string
       duration (int, required): Numeric value of the duration to be checked, used in conjuction with duration_type
       duration_type (str, required): Duration_type from Snowflake. Valid values include: year, month, day, week, quarter, hour, minute, or second.'

    Returns:
        The Python list of dictionary containing: 'table': the archived table name to be dropped, 'sql': the drop sql
    """
    try:
        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('table_name argument is required')
            exit(InvalidArgsCode)
        if duration_type is None:
            print('duration_type argument is required')
            exit(InvalidArgsCode)
        if duration_type.lower() not in ['year', 'month', 'day', 'week', 'quarter', 'hour', 'minute', 'second']:
            print('duration_type is not a valid duration_type from Snowflake.  Valid types include: year, month, day, week, quarter, hour, minute, or second.')
            exit(InvalidArgsCode)
        if duration is None:
            print('duration argument is required')
            exit(InvalidArgsCode)

        searchTableSql = """
                  SELECT TABLE_NAME FROM INFORMATION_SCHEMA.TABLES 
                  WHERE  TABLE_NAME LIKE :table_name 
                  AND  TABLE_SCHEMA ='""" + schema_name.upper() + """'"""
        searchTableSql = text(searchTableSql)
        like_table_name = table_name + '%'
        resultSet = pd.read_sql(searchTableSql, LoadEngine, params={'table_name': like_table_name})
        archive_tables = resultSet.table_name

        drop_list = list()
        if not archive_tables.empty:
            # for each archive table, get the archive date from table_name, set to None if the date cannot be found
            for archive_table in archive_tables:
                archive_table = str(archive_table).upper()
                archive_date = None
                try:
                    #date_part = datetime.datetime.strptime(archive_table[-12:-4], '%Y%m%d')
                    # Check for Tablename with Date based on delimiter
                    last_part = archive_table.rsplit('_',1)[-1]
                    date_part = datetime.datetime.strptime(last_part[:8], '%Y%m%d')
                    archive_date = date_part.strftime('%Y-%m-%d')
                    print('----->archive date check: ' + str(archive_date))
                except ValueError:
                    archive_date = None

                # if this table is in archive table form, check purge condition and drop if satisfied:
                if archive_date is not None:
                    if checkPurgeCondition(LoadEngine, archive_date, duration, duration_type):
                        sqlQuery = "DROP TABLE IF EXISTS " + schema_name + "." + archive_table + ";"
                        _table = schema_name + "." + archive_table

                        _dict = dict()
                        _dict['table'] = _table
                        _dict['sql'] = sqlQuery
                        drop_list.append(_dict)

        return drop_list

    except Exception as e:
        errorStr = 'ERROR (getPurgeTargetDropArchive)' + str(e)
        print(errorStr)
        raise


def getPurgeTargetDrop(LoadEngine, schema_name, table_name, date_column, duration_type, duration):
    """Process: Purge
        getPurgeTargetDrop checks the purge condition then returns a drop table sql statement if the purge condition is satisfied.
        The purge condition is specified by whether the max value from date_column is older than the checking period (specified by duration+ duration_type)

        Args:
           LoadEngine (object, required):  The handle for the Snowflake connection
           schema_name (str, required):  The schema name string
           table_name (str, required):  The table name string
           date_column (str, required):  The column name string that contains date values to be checked
           duration (int, required): Numeric value of the duration to be checked, used in conjuction with duration_type
           duration_type (str, required): Duration_type from Snowflake. Valid values include: year, month, day, week, quarter, hour, minute, or second.'

        Returns:
            True/False
        """
    try:
        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('table_name argument is required')
            exit(InvalidArgsCode)
        if date_column is None:
            print('date_column argument is required')
            exit(InvalidArgsCode)
        if duration_type is None:
            print('duration_type argument is required')
            exit(InvalidArgsCode)
        if duration_type.lower() not in ['year', 'month', 'day', 'week', 'quarter', 'hour', 'minute', 'second']:
            print('duration_type is not a valid duration_type from Snowflake.  Valid types include: year, month, day, week, quarter, hour, minute, or second.')
            exit(InvalidArgsCode)
        if duration is None:
            print('duration argument is required')
            exit(InvalidArgsCode)

        sqlQuery = """ SELECT 1 FROM INFORMATION_SCHEMA.TABLES 
          WHERE  TABLE_NAME ='""" + table_name.upper() + """' 
          AND  TABLE_SCHEMA ='""" + schema_name.upper() + """'
          """
        result = pd.read_sql(sqlQuery, LoadEngine)

        # check if table exists
        if not result.empty:
            # get maximum value found in purge_column
            sqlQuery = 'SELECT MAX(' + date_column + ') as max_value FROM ' + schema_name + '.' + table_name
            result = pd.read_sql(sqlQuery, LoadEngine)
            max_date_value = result.max_value[0]

            # only drop once max_date_value is found
            if max_date_value is not None:
                # if purge condition is satisfied, get drop sql
                if checkPurgeCondition(LoadEngine, max_date_value, duration, duration_type):
                    sqlQuery = 'DROP TABLE IF EXISTS ' + schema_name + '.' + table_name +';'
                    msg = schema_name + '.' + table_name + ' is dropped'
                else:
                    msg = 'Conditions are not satisfied. ' + schema_name + '.' + table_name + ' is not dropped'
            else:
                msg = 'No data found in column: ' + date_column + '. ' + schema_name + '.' + table_name + ' is not dropped'
        else:
            sqlQuery = ''
            msg = schema_name + '.' + table_name + ' is not found'

        return {'msg': msg, 'sql': sqlQuery}

    except Exception as e:
        errorStr = 'ERROR (getPurgeTargetDrop)' + str(e)
        print(errorStr)
        raise


def getPurgeStageDrop(LoadEngine, schema_name, table_name, date_value, duration_type, duration):
    """Process: Purge
        getPurgeSTageDrop checks the purge condition then returns a drop table sql statement if the purge condition is satisfied.
        The purge condition is specified by whether date_value is older than the checking period (specified by duration+ duration_type)

        Args:
           LoadEngine (object, required):  The handle for the Snowflake connection
           schema_name (str, required):  The schema name string
           table_name (str, required):  The table name string
           date_value (str, required):  The value date to be compare for purge condition
           duration (int, required): Numeric value of the duration to be checked, used in conjuction with duration_type
           duration_type (str, required): Duration_type from Snowflake. Valid values include: year, month, day, week, quarter, hour, minute, or second.'

        Returns:
            True/False
        """
    try:
        if LoadEngine is None:
            print('LoadEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('table_name argument is required')
            exit(InvalidArgsCode)
        if date_value is None:
            print('date_value argument is required')
            exit(InvalidArgsCode)
        if duration_type is None:
            print('duration_type argument is required')
            exit(InvalidArgsCode)
        if duration_type.lower() not in ['year', 'month', 'day', 'week', 'quarter', 'hour', 'minute', 'second']:
            print('duration_type is not a valid duration_type from Snowflake.  Valid types include: year, month, day, week, quarter, hour, minute, or second.')
            exit(InvalidArgsCode)
        if duration is None:
            print('duration argument is required')
            exit(InvalidArgsCode)

        sqlQuery = ''
        msg = ''
        if checkPurgeCondition(LoadEngine, date_value, duration, duration_type):
            sqlQuery = 'DROP TABLE IF EXISTS ' + schema_name + '.' + table_name + ';'
            sqlQuery += 'DROP TABLE IF EXISTS ' + schema_name + '.' + table_name + '_ERROR;'
            msg = schema_name + '.' + table_name + ' is dropped'
        return {'msg': msg, 'sql': sqlQuery}

    except Exception as e:
        errorStr = 'ERROR (getPurgeStageDrop)' + str(e)
        print(errorStr)
        raise
