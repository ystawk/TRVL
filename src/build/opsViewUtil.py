
#------------------------------------------------------------------------------
#  Name:  opsViewUtil.py
#
#  Purpose: The view creation function
#
#------------------------------------------------------------------------------
#  Change History
#------------------------------------------------------------------------------
#  Who       When          What
#------------------------------------------------------------------------------
#  C.Palmer  2022-06-23    Updated to cast batch_id, Add cr_source_code
#  C.Palmer  2023-01-04    file_status - all caps
#  C.Palmer  2023-01-06    change isnull to coalesce for postgresql
#  Y.Tawk    2024-04-16    Update rekey view type 'cdi_input_rekey_from_archive' to allow going back x number of months
#                          Rewrote view logic for performance improvements
#------------------------------------------------------------------------------
import pandas as pd
from sqlalchemy import text

successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'
import opsLookupUtil as lkp
import getLoadConfig
import opsLoadUtil as ld

party_view = getLoadConfig.getEnv("party_view")
tgt_schema = getLoadConfig.getEnv("tgt_schema")
cdi_input_prefix = getLoadConfig.getEnv("cdi_input_prefix")

if party_view[:5] == 'ERROR':
    party_view = 'VW__PARTY_CR_INC'

# Returns the requested View Create Statement
def getViewCreate(MetaEngine, batch_id, view_type, object_name, stage_schema, stg_table, cr_flag='N', isn_flag='Y', mid_schema ='mid', cr_type='EE'):
    try:
        # 2019/03/14: add cr_type session to account for various types of CR
        if cr_type is None:
            cr_source_code = 'KB_Match_Output'
        elif cr_type == 'KB':
            cr_source_code = 'KB_Match_Output'
        elif cr_type == 'EE':
            cr_source_code = 'crcdi_ee_client_output'
        else:
            cr_source_code = 'KB_Match_Output'
        ########################

        strSQL = None
        # Creates a Stage View for a Batch and Source based on files that were staged for that batch. Drop view if no file is found.
        if view_type == 'stage':
            sqlQuery = """
            SELECT DISTINCT df.file_id, s.source_id
                FROM BATCH_DATA_FILE bdf
                JOIN DATA_FILE df
                  ON bdf.file_id = df.file_id
                JOIN SOURCE s
                  ON df.object_id = s.source_id
            WHERE s.source_code = :object_name
              AND bdf.batch_id = :batch_id
              AND df.file_status = 'STAGED'
            """
            fp = pd.read_sql(text(sqlQuery), MetaEngine, params={'object_name': object_name, 'batch_id': int(batch_id)})
            if fp.shape[0] != 0:
                strSQL = """CREATE OR REPLACE VIEW """ + stage_schema.upper() + """.VW_""" + stg_table.upper() + """ AS"""
                for i, row in fp.iterrows():
                    file_pad = str(fp.file_id[i]).zfill(7)
                    if i > 0:
                        strSQL = strSQL + """ UNION ALL """
                    strSQL = strSQL + """
                    SELECT """ + str(fp.file_id[i]) + """ as file_id, """ + str(fp.source_id[i]) + """ as source_id, *
                    FROM """ + stage_schema.upper() + """.""" + stg_table.upper() + """_""" + file_pad + """
                    """
            else:
                strSQL = """DROP VIEW IF EXISTS """ + stage_schema.upper() + """.VW_""" + stg_table.upper() + """;"""

        # Creates a Stage View for a Batch and Source based on files that were staged for that batch. Create an empty view if no file is found
        if view_type == 'stage_persist':
            sqlQuery = """
            SELECT DISTINCT df.file_id, s.source_id
                FROM BATCH_DATA_FILE bdf
                JOIN DATA_FILE df
                  ON bdf.file_id = df.file_id
                JOIN SOURCE s
                  ON df.object_id = s.source_id
            WHERE s.source_code = :object_name
              AND bdf.batch_id = :batch_id
              AND df.file_status = 'STAGED'
            """
            fp = pd.read_sql(text(sqlQuery), MetaEngine, params={'object_name': object_name, 'batch_id': int(batch_id)})

            # if no file, create an empty table & create the stage view point to the empty table
            temp_stage_table = 'X__' + stg_table

            if fp.shape[0] == 0:
                # create an empty stage table
                sourceAttrib = lkp.getSourceAttributesByName(MetaEngine, object_name)
                source_id = int(sourceAttrib.source_id.iloc[0][0])
                add_record_id_ind = str(sourceAttrib.add_record_id_ind[0])
                strSQL = ld.getStageTableCreate(MetaEngine, source_id, stage_schema, temp_stage_table, add_record_id_ind)

                if str(strSQL).endswith(";"):
                    strSQL = strSQL[:-1]
                strSQL += ";"

                strSQL += """
                    CREATE OR REPLACE VIEW """ + stage_schema.upper() + """.VW_""" + stg_table.upper() + """ AS
                    SELECT 0 AS file_id, 0 AS source_id, * 
                    FROM """ + stage_schema.upper() + """.""" + temp_stage_table + """;"""
            else:
                # if file(s) found for the current batch, drop the empty table & create the view as normal stage view
                strSQL = """DROP TABLE IF EXISTS """ + stage_schema.upper() + """.""" + temp_stage_table + """;"""

                strSQL += """CREATE OR REPLACE VIEW """ + stage_schema.upper() + """.VW_""" + stg_table.upper() + """ AS"""
                for i, row in fp.iterrows():
                    file_pad = str(fp.file_id[i]).zfill(7)
                    if i > 0:
                        strSQL = strSQL + """ UNION ALL """
                    strSQL = strSQL + """
                    SELECT """ + str(fp.file_id[i]) + """ as file_id, """ + str(fp.source_id[i]) + """ as source_id, *
                    FROM """ + stage_schema.upper() + """.""" + stg_table.upper() + """_""" + file_pad + """
                    """
        # Creates a Suppression Stage View for a Batch and Source based on files that were staged for that batch.
        if view_type == 'stage_suppress':
            sqlQuery = """
            SELECT DISTINCT df.file_id, s.source_id
                FROM BATCH_DATA_FILE bdf
                JOIN DATA_FILE df
                  ON bdf.file_id = df.file_id
                JOIN SOURCE s
                  ON df.object_id = s.source_id
            WHERE s.source_code = :object_name
              AND bdf.batch_id = :batch_id 
              AND df.file_status = 'STAGED'
            """
            fp = pd.read_sql(text(sqlQuery), MetaEngine, params={'object_name': object_name, 'batch_id': int(batch_id)})
            if fp.shape[0] != 0:
                strSQL = """CREATE OR REPLACE VIEW """ + stage_schema.upper() + """.VW_""" + stg_table.upper() + """_SUPPRESS as
                """
                for i, row in fp.iterrows():
                    file_pad = str(fp.file_id[i]).zfill(7)
                    if i > 0:
                        strSQL = strSQL + """ UNION ALL """
                    strSQL = strSQL + """
                    SELECT """ + str(fp.file_id[i]) + """ as file_id, """ + str(fp.source_id[i]) + """ as source_id, *
                    FROM """ + stage_schema.upper() + """.""" + stg_table.upper() + """_""" + file_pad + """;
                    """
            else:
                strSQL = """DROP VIEW IF EXISTS """ + stage_schema.upper() + """.VW_""" + stg_table.upper() + """_SUPPRESS;"""

        # Creates a CDI Input view over source cdi input views based on what is in the batch
        if (
            view_type == 'cdi_input' or
            view_type == 'cdi_input_suppress'
            ):

            sqlQuery = """
            SELECT DISTINCT s.source_code
                FROM BATCH_DATA_FILE bdf
                JOIN DATA_FILE df
                  ON bdf.file_id = df.file_id
                JOIN SOURCE s
                  ON df.object_id = s.source_id
            WHERE bdf.batch_id = :batch_id 
              AND s.cr_flag = 'Y'
            """
            fp = pd.read_sql(text(sqlQuery), MetaEngine, params={'object_name': object_name, 'batch_id': int(batch_id)})
            if fp.shape[0] != 0:
                strSQL = """CREATE OR REPLACE VIEW """ + stage_schema.upper() + """.VW_""" + view_type.upper() + """ as
                """
                for i, row in fp.iterrows():
                    if i > 0:
                        strSQL = strSQL + """ UNION ALL """
                    strSQL = strSQL + """
                    SELECT *
                    FROM """ + stage_schema.upper() + """.""" + str(cdi_input_prefix) + str(fp.source_code[i]).upper() + """_CDI_INPUT
                    """
            else:
                strSQL = """DROP VIEW IF EXISTS """ + stage_schema.upper() + """.VW_""" + view_type.upper() + """;"""

        # Creates a CDI Input view over source cdi input views based on what is in the batch
        if view_type == 'cdi_input_rekey_tables':

            sqlQuery = """
            SELECT DISTINCT s.source_code
                FROM SOURCE s
            WHERE s.cr_rekey_flag = 'Y'
            """
            fp = pd.read_sql(text(sqlQuery), MetaEngine)
            if fp.shape[0] != 0:
                strSQL = """CREATE OR REPLACE VIEW """ + stage_schema.upper() + """.VW_STG_REKEY_CDI_INPUT as
                """
                for i, row in fp.iterrows():
                    if i > 0:
                        strSQL = strSQL + """ UNION ALL """
                    strSQL = strSQL + """
                    SELECT *
                    FROM """ + stage_schema.upper() + """.STG_""" + str(fp.source_code[i]).upper() + """_CDI_INPUT
                    """
            else:
                strSQL = """DROP VIEW IF EXISTS """ + stage_schema.upper() + """.VW_STG_REKEY_CDI_INPUT;"""

        # Creates a Party cR View based on active files
        if view_type == 'party_cr':
            sqlQuery = """

            SELECT DISTINCT df.file_id
                FROM DATA_FILE df
                JOIN SOURCE s
                  ON df.object_id = s.source_id
                JOIN BATCH_DATA_FILE bdf
                  ON df.file_id = bdf.file_id
                JOIN BATCH b
                  ON bdf.batch_id = b.batch_id
            WHERE s.source_code = :cr_source_code
              AND batch_name <> 'suppression_batch'
              AND df.file_id >= (
                SELECT COALESCE(MAX(df.file_id),0)
                  FROM DATA_FILE df
                  JOIN BATCH_DATA_FILE bdf
                    ON df.file_id = bdf.file_id
                  JOIN BATCH b
                    ON bdf.batch_id = b.batch_id
                  JOIN SOURCE s
                    ON df.object_id = s.source_id
                WHERE s.source_code = :cr_source_code
                  AND b.batch_name = 'cr_rekey_batch'
              AND df.file_status IN ('STAGED','COMPLETED','PURGED')
                )
            """
            fp = pd.read_sql(text(sqlQuery), MetaEngine, params={'cr_source_code': cr_source_code})

            sqlQuery = """

            SELECT DISTINCT df.file_id
                FROM DATA_FILE df
                JOIN SOURCE s
                  ON df.object_id = s.source_id
            WHERE s.sub_category = 'incremental'
              AND s.cr_flag = 'Y'
            UNION
            SELECT DISTINCT file_id
            FROM (
                SELECT df.file_id, ROW_NUMBER() OVER (PARTITION BY s.source_id ORDER BY file_id DESC) as row_num
                    FROM DATA_FILE df
                    JOIN SOURCE s
                      ON df.object_id = s.source_id
                WHERE s.sub_category = 'full_refresh'
                  AND s.cr_flag = 'Y'
                ) a
            WHERE a.row_num = 1

            """
            af = pd.read_sql(text(sqlQuery), MetaEngine)

            if fp.shape[0] != 0:
                selectSTR = ''
                whereSTR = ''
                for i, row in fp.iterrows():
                    file_pad = str(fp.file_id[i]).zfill(7)
                    if i > 0:
                        selectSTR = selectSTR + """ UNION ALL """
                    selectSTR = selectSTR + """
                    SELECT *
                    FROM """ + stage_schema.upper() + """.PARTY_CR_""" + file_pad + """
                    """
                for i,row in af.iterrows():
                    if i > 0:
                        whereSTR = whereSTR + """, """
                    whereSTR = whereSTR + str(af.file_id[i])

                strSQL = """CREATE OR REPLACE VIEW """ + stage_schema.upper() + """.VW_PARTY_CR as 
                SELECT * FROM (""" + selectSTR + """) a WHERE file_id IN (""" +whereSTR + """)
                """
            else:
                strSQL = """DROP VIEW IF EXISTS """ + stage_schema.upper() + """.VW_PARTY_CR;"""

        # Creates a Party cR View based on active files
        if view_type == 'party_cr_all':

            sqlQuery = """

            SELECT DISTINCT df.file_id
                FROM DATA_FILE df
                JOIN SOURCE s
                  ON df.object_id = s.source_id
            WHERE s.source_code = :cr_source_code
              AND df.file_id >= (
                SELECT COALESCE(MAX(df.file_id),0)
                  FROM DATA_FILE df
                  JOIN BATCH_DATA_FILE bdf
                    ON df.file_id = bdf.file_id
                  JOIN BATCH b
                    ON bdf.batch_id = b.batch_id
                  JOIN SOURCE s
                    ON df.object_id = s.source_id
                WHERE s.source_code = :cr_source_code
                  AND b.batch_name = 'cr_rekey_batch'
                )
              AND df.file_status IN ('STAGED','COMPLETED','PURGED')
            """
            fp = pd.read_sql(text(sqlQuery), MetaEngine, params={'cr_source_code': cr_source_code})

            if fp.shape[0] != 0:
                strSQL = """CREATE OR REPLACE VIEW """ + stage_schema.upper() + """.VW_PARTY_CR_ALL AS """
                selectSTR = ''
                for i, row in fp.iterrows():
                    file_pad = str(fp.file_id[i]).zfill(7)
                    if i > 0:
                        selectSTR = selectSTR + """ UNION ALL """
                    selectSTR = selectSTR + """
                    SELECT *
                    FROM """ + stage_schema.upper() + """.PARTY_CR_""" + file_pad + """
                    """
                strSQL = strSQL + selectSTR
            else:
                strSQL = """DROP VIEW IF EXISTS """ + stage_schema.upper() + """.VW_PARTY_CR_ALL;"""

        # Creates a Party cR View based on current batch
        if (
            view_type == 'party_cr_batch' or
            view_type == 'party_cr_suppression'
            ):

            sqlQuery = """
            SELECT DISTINCT df.file_id
                FROM DATA_FILE df
                JOIN BATCH_DATA_FILE bdf
                  ON df.file_id = bdf.file_id
                JOIN SOURCE s
                  ON df.object_id = s.source_id
            WHERE s.source_code = :cr_source_code
              AND bdf.batch_id = :batch_id
              AND df.file_status = 'STAGED'
            """
            fp = pd.read_sql(text(sqlQuery), MetaEngine, params={'batch_id': int(batch_id), 'cr_source_code': cr_source_code})

            if fp.shape[0] != 0:
                # view_name = """VW_""" + view_type.upper()
                selectSTR = ''
                for i, row in fp.iterrows():
                    file_pad = str(fp.file_id[i]).zfill(7)
                    if i > 0:
                        selectSTR = selectSTR + """ UNION ALL """
                    selectSTR = selectSTR + """
                    SELECT *
                    FROM """ + stage_schema.upper() + """.PARTY_CR_""" + file_pad + """
                    """
                strSQL = """CREATE OR REPLACE VIEW """ + stage_schema.upper() + """.VW_""" + view_type.upper() + """ as 
                """ + selectSTR + """
                """
            else:
                strSQL = """DROP VIEW IF EXISTS """ + stage_schema.upper() + """.VW_""" + view_type.upper() + """;"""

        # Creates a Stage View based on active files
        if view_type == 'stage_all':

            sqlQuery = """

            SELECT DISTINCT df.file_id, s.source_id, s.sub_category
                FROM DATA_FILE df
                JOIN SOURCE s
                  ON df.object_id = s.source_id
            WHERE s.source_code = :object_name
              AND df.file_status = 'STAGED'
            ORDER BY df.file_id DESC

            """
            fp = pd.read_sql(text(sqlQuery), MetaEngine, params={'object_name': object_name, 'batch_id': int(batch_id)})
            if fp.shape[0] != 0:
                strSQL = """CREATE OR REPLACE VIEW """ + stage_schema.upper() + """.VW_""" + stg_table.upper() + """ as
                """
                if fp.sub_category[0] == 'incremental':
                    for i, row in fp.iterrows():
                        file_pad = str(fp.file_id[i]).zfill(7)
                        if i > 0:
                            strSQL = strSQL + """ UNION ALL """
                        strSQL = strSQL + """
                        SELECT """ + str(fp.file_id[i]) + """ as file_id, """ + str(fp.source_id[i]) + """ as source_id, *
                        FROM """ + stage_schema.upper() + """.""" + stg_table.upper() + """_""" + file_pad + """
                        """
                elif fp.sub_category[0] == 'full_refresh':
                    for i, row in fp.iterrows():
                        if i == 0:
                            file_pad = str(fp.file_id[i]).zfill(7)
                            strSQL = strSQL + """
                            SELECT """ + str(fp.file_id[i]) + """ as file_id, """ + str(fp.source_id[i]) + """ as source_id, *
                            FROM """ + stage_schema.upper() + """.""" + stg_table.upper() + """_""" + file_pad + """
                            """
            else:
                strSQL = """DROP VIEW IF EXISTS """ + stage_schema.upper() + """.VW_""" + stg_table.upper() + """;"""
        # Creates a Stage View for cR-KB Rekey
        if view_type == 'stage_rekey':
            sqlQuery = """

            SELECT DISTINCT df.file_id, s.source_id, s.sub_category
                FROM DATA_FILE df
                JOIN SOURCE s
                  ON df.object_id = s.source_id
                JOIN BATCH_DATA_FILE bdf
                  ON df.file_id = bdf.file_id
                JOIN BATCH b
                  ON bdf.batch_id = b.batch_id
            WHERE s.source_code = :object_name
              AND df.file_status NOT IN ('RECEIVED', 'VALIDATED')
              AND b.batch_status = 'COMPLETED'
            ORDER BY df.file_id DESC

            """
            fp = pd.read_sql(text(sqlQuery), MetaEngine, params={'object_name': object_name, 'batch_id': int(batch_id)})
            if fp.shape[0] != 0:
                strSQL = """CREATE OR REPLACE VIEW """ + stage_schema.upper() + """.VW_""" + stg_table.upper() + """ as
                """
                strSQL = strSQL + """
                SELECT a.* FROM (
                """
                if fp.sub_category[0] == 'incremental':
                    for i, row in fp.iterrows():
                        file_pad = str(fp.file_id[i]).zfill(7)
                        if i > 0:
                            strSQL = strSQL + """ UNION ALL """
                        strSQL = strSQL + """
                        SELECT """ + str(fp.file_id[i]) + """ as file_id, """ + str(fp.source_id[i]) + """ as source_id, *
                        FROM """ + stage_schema.upper() + """.""" + stg_table.upper() + """_""" + file_pad + """
                        """
                elif fp.sub_category[0] == 'full_refresh':
                    for i, row in fp.iterrows():
                        if i == 0:
                            file_pad = str(fp.file_id[i]).zfill(7)
                            strSQL = strSQL + """
                            SELECT """ + str(fp.file_id[i]) + """ as file_id, """ + str(fp.source_id[i]) + """ as source_id, *
                            FROM """ + stage_schema.upper() + """.""" + stg_table.upper() + """_""" + file_pad + """
                            """

                strSQL = strSQL + """
                ) a 
                JOIN 
                """

                stg_view = '%' + stg_table.upper()

                sqlQuery = """
        
                SELECT *
                FROM TARGET_VIEW
                WHERE source_object_name like :stg_view
        
                """
                tp = pd.read_sql(text(sqlQuery), MetaEngine, params={'stg_view': stg_view})
                if tp.shape[0] == 0:
                    print('There is no TARGET_VIEW record for this source.')
                    exit()
                else:
                    strSQL = strSQL + tgt_schema.lower() + """.""" + tp.mdb_table_name[0].lower() + """ b
                    ON a.file_id = b.file_id
                    AND a.record_id = b.record_id
                    """

            else:
                strSQL = """DROP VIEW IF EXISTS """ + stage_schema.upper() + """.VW_""" + stg_table.upper() + """;"""

        # Creates a view in 'mid' schema for Merkle ID creation
        if view_type == 'node_view':
            if object_name == 'cr_rekey_batch':
                source = lkp.getSourceListForFiles(MetaEngine)
                if source.shape[0] != 0:
                    strSQL = """CREATE OR REPLACE VIEW """ + mid_schema.upper() + """.mid_""" + object_name.lower() + """ AS """
                    for x, y in source.iterrows():
                        if source.cr_rekey_flag[x] == 'Y':
                            stg_table = source.stage_name[x]
                            strSQL = strSQL + """
                                           SELECT *
                                           FROM """ + mid_schema.upper() + """.mid_""" + source.source_code[x].lower() + """
                                       UNION ALL"""
                    strSQL = text(strSQL)
                    strSQL = str(strSQL)[:-10]
                else:
                    strSQL = """DROP VIEW IF EXISTS """ + mid_schema.upper() + """.mid_""" + object_name.lower() + """;"""
            else:
                nl = lkp.getNodeListBySourceCode(MetaEngine, object_name, isn_flag=isn_flag, cr_flag=cr_flag)
                if nl.shape[0] != 0:
                    strSQL = """CREATE OR REPLACE VIEW """ + mid_schema.upper() + """.mid_""" + object_name.lower() + """ as """
                    for i, x in nl.iterrows():
                        left_col = nl.left_col[i]
                        right_col = nl.right_col[i]

                        if nl.left_col[i] == 'ISN':
                            #left_col = """(LPAD(CAST(stg.file_id as varchar(max)),8,'0') || LPAD(CAST(stg.record_id as varchar(max)),12,'0'))"""
                            left_col = """(LPAD(CAST(stg.file_id as varchar(max)),8,'0') ||   LPAD(CAST(stg.record_id as varchar(max)),10,'0') || '01')"""
                        if nl.right_col[i] == 'ISN':
                            #right_col = """(LPAD(CAST(stg.file_id as varchar(max)),8,'0')|| LPAD(CAST(stg.record_id as varchar(max)),12,'0'))"""
                            right_col = """(LPAD(CAST(stg.file_id as varchar(max)),8,'0') ||   LPAD(CAST(stg.record_id as varchar(max)),10,'0') || '01')"""

                        if nl.left_col[i] == 'masterID':
                            left_col = nl.left_master[i]
                        if nl.right_col[i] == 'masterID':
                            right_col = nl.right_master[i]

                        strSQL = strSQL + """
                            SELECT DISTINCT
                              CAST('""" + nl.left_col[i] + """' as varchar(max)) as source_code_left,
                              CAST(""" + left_col + """ as varchar(max)) as key_left,
                              CAST('""" + nl.right_col[i] + """' as varchar(max)) as source_code_right,
                              CAST(""" + right_col + """ as varchar(max)) as key_right
                            FROM """ + stage_schema + """.VW_""" + stg_table.upper() + """ stg """

                        if nl.left_col[i] == 'cr_indiv_key' or nl.right_col[i] == 'cr_indiv_key':
                            strSQL = strSQL + """
                            LEFT JOIN """ + stage_schema + """.""" + party_view + """ cr
                                   ON stg.file_id = cr.file_id
                                  AND stg.record_id = cr.record_id
                                  AND cr.cr_cdi_created_record_flag = 'N'"""

                        strSQL = strSQL + """
                            WHERE """ + left_col + """ is not NULL
                                  AND """ + right_col + """ is not NULL
                        UNION ALL"""
                    strSQL = text(strSQL)
                    strSQL = str(strSQL)[:-10]
                else:
                    strSQL = """DROP VIEW IF EXISTS """ + mid_schema.upper() + """.mid_""" + object_name.lower() + """;"""

        # Creates a MID view over source MID input views based on what is in the batch
        if view_type == 'node_batch_view':
            if object_name == 'cr_rekey_batch':
                strSQL = """CREATE OR REPLACE VIEW """ + mid_schema.upper() + """.mid_batch_input 
                            AS SELECT * FROM """ + mid_schema.upper() + """.mid_rekey"""
            else:
                sqlQuery = """
    
                SELECT DISTINCT s.source_code
                    FROM BATCH_DATA_FILE bdf
                    JOIN DATA_FILE df
                      ON bdf.file_id = df.file_id
                    JOIN SOURCE s
                      ON df.object_id = s.source_id
                    LEFT JOIN SOURCE_FEED_COLUMN sfc
                      ON s.source_id = sfc.source_id
                WHERE bdf.batch_id = :batch_id
                  AND df.file_status = 'STAGED'
                  AND (
                        s.cr_flag = 'Y'
                    OR  (sfc.column_property in ('key_node','master_key_node')))
    
                """
                #todo: CHANGE FOR DSA
                fp = pd.read_sql(text(sqlQuery), MetaEngine, params={'batch_id': int(batch_id)})
                if fp.shape[0] != 0:
                    strSQL = """CREATE OR REPLACE VIEW """ + mid_schema.upper() + """.mid_batch_input as
                    """
                    for i, row in fp.iterrows():
                        if i > 0:
                            strSQL = strSQL + """ UNION ALL """
                        strSQL = strSQL + """
                        SELECT *
                        FROM """ + mid_schema.upper() + """.mid_""" + str(fp.source_code[i]).lower() + """
                        """
                else:
                    strSQL = """DROP VIEW IF EXISTS """ + mid_schema.upper() + """.mid_batch_input;"""

        # Creates a CDI Input view over VW__STG_CDI_INPUT_ARCHIVE joining with mdb table for each source for rekey
        # processs
        if view_type == 'cdi_input_rekey_from_archive':
            sqlQuery = """
            SELECT t.mdb_table_name, t.cr_rekey_col_name, t.cr_rekey_max_months
              FROM TARGET_VIEW t
             WHERE t.cr_rekey_ind = 'Y'
             ORDER BY t.mdb_table_name
            """

            df = pd.read_sql(text(sqlQuery), MetaEngine)

            if df.shape[0] != 0:
                ##YTAWK20240416
                strSQL = """CREATE OR REPLACE VIEW """ + stage_schema.upper() + """.VW_STG_REKEY_CDI_INPUT as
                            SELECT a.*
                              FROM """ + stage_schema.upper() + """.VW__STG_CDI_INPUT_ARCHIVE a
                              JOIN (
                        """
                for i, row in df.iterrows():
                    if i > 0:
                        strSQL = strSQL + """
                                             UNION ALL\n"""
                
                    strSQL = strSQL + """
                                        SELECT file_id, record_id
                                           FROM """ + tgt_schema + """.""" + str(row.mdb_table_name)
                    if row.cr_rekey_col_name is not None and row.cr_rekey_max_months is not None:
                        strSQL = strSQL + """
                                             WHERE DATEDIFF (MONTH, """ + row.cr_rekey_col_name + """, CURRENT_DATE) <= """ + str(row.cr_rekey_max_months)
                ## END YTAWK20240416
                        
                strSQL = strSQL + """)  x
                    ON a.file_id = x.file_id
                    AND a.record_id = x.record_id """
                
            else:
                strSQL = """DROP VIEW IF EXISTS """ + stage_schema.upper() + """.VW_STG_REKEY_CDI_INPUT;"""

        return strSQL

    except Exception as e:
        errorStr = 'ERROR (getViewCreate)' + str(e)
        print(errorStr)
        raise


