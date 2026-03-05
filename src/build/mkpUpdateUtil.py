# mkpUpdateUtil.py
##################
# SVN Properties #
##################
# $Rev: 1407 $
# $Author: PCLC0\ttran $
# $Date: 2019-11-21 09:45:13 -0500 (Thu, 21 Nov 2019) $
##################
import pandas as pd
import datetime


def executeQuery(dbEngine, sqlQuery):
    try:
        connection = dbEngine.raw_connection()
        cursor = connection.cursor()
        # print(sqlQuery)
        cursor.execute(sqlQuery)
        connection.commit()
        cursor.close()

    except Exception as e:
        errorStr = 'ERROR (executeQuery): ' + str(e)
        print(errorStr)
        raise


def _executeQueryAutoCommit(dbEngine, sqlQuery):
    try:
        # print(sqlQuery)
        conn = dbEngine.connect()
        conn.execution_options(isolation_level="AUTOCOMMIT").execute(sqlQuery)
        conn.close()

    except Exception as e:
        errorStr = 'ERROR (_executeQueryAutoCommit): ' + str(e)
        print(errorStr)
        raise


def create_new_edge_table(db_engine, schema, new_edge_table, stage_table, node_table):
    """This functions truncate/drop and reload the new_edge working table for each run from stage table"""
    try:
        sqlQuery = """ 
                CREATE OR REPLACE TABLE """ + schema + """.""" + new_edge_table + """ (NID_L, NID_R) AS
                SELECT DISTINCT NID_L, NID_R 
                FROM (
                    SELECT  N1.NID NID_L, N2.NID NID_R
                    FROM """ + schema + """.""" + stage_table + """ STG
                    JOIN """ + schema + """.""" + node_table + """ N1 ON STG.SOURCE_CODE_LEFT = N1.SOURCE_CODE AND STG.KEY_LEFT = N1.SOURCE_KEY
                    JOIN """ + schema + """.""" + node_table + """ N2 ON STG.SOURCE_CODE_RIGHT = N2.SOURCE_CODE AND STG.KEY_RIGHT = N2.SOURCE_KEY
                    WHERE STG.SOURCE_CODE_LEFT <> 'masterID' AND STG.SOURCE_CODE_RIGHT <> 'masterID'
                    GROUP BY  N1.NID, N2.NID
                    UNION ALL
                    SELECT  N2.NID NID_L, N1.NID NID_R
                    FROM """ + schema + """.""" + stage_table + """ STG
                    JOIN """ + schema + """.""" + node_table + """ N1 ON STG.SOURCE_CODE_LEFT = N1.SOURCE_CODE AND STG.KEY_LEFT = N1.SOURCE_KEY
                    JOIN """ + schema + """.""" + node_table + """ N2 ON STG.SOURCE_CODE_RIGHT = N2.SOURCE_CODE AND STG.KEY_RIGHT = N2.SOURCE_KEY
                    WHERE STG.SOURCE_CODE_LEFT <> 'masterID' AND STG.SOURCE_CODE_RIGHT <> 'masterID'
                    GROUP BY  N1.NID, N2.NID
                    UNION ALL
                    SELECT  N1.NID NID_L, N2.NID NID_R
                    FROM """ + schema + """.""" + stage_table + """ STG
                    JOIN """ + schema + """.""" + node_table + """ N1 ON STG.KEY_LEFT = CAST(N1.NID AS VARCHAR(8000))
                    JOIN """ + schema + """.""" + node_table + """ N2 ON STG.SOURCE_CODE_RIGHT = N2.SOURCE_CODE AND STG.KEY_RIGHT = N2.SOURCE_KEY
                    WHERE STG.SOURCE_CODE_LEFT = 'masterID' AND STG.SOURCE_CODE_RIGHT <> 'masterID'
                    GROUP BY  N1.NID, N2.NID
                    UNION ALL
                    SELECT  N2.NID NID_L, N1.NID NID_R
                    FROM """ + schema + """.""" + stage_table + """ STG
                    JOIN """ + schema + """.""" + node_table + """ N1 ON STG.KEY_LEFT = CAST(N1.NID AS VARCHAR(8000))
                    JOIN """ + schema + """.""" + node_table + """ N2 ON STG.SOURCE_CODE_RIGHT = N2.SOURCE_CODE AND STG.KEY_RIGHT = N2.SOURCE_KEY
                    WHERE STG.SOURCE_CODE_LEFT = 'masterID' AND STG.SOURCE_CODE_RIGHT <> 'masterID'
                    GROUP BY  N1.NID, N2.NID
                    UNION ALL
                    SELECT  N1.NID NID_L, N2.NID NID_R
                    FROM """ + schema + """.""" + stage_table + """ STG
                    JOIN """ + schema + """.""" + node_table + """ N1 ON STG.SOURCE_CODE_LEFT = N1.SOURCE_CODE AND STG.KEY_LEFT = N1.SOURCE_KEY
                    JOIN """ + schema + """.""" + node_table + """ N2 ON STG.KEY_RIGHT = CAST(N2.NID AS VARCHAR(8000))
                    WHERE STG.SOURCE_CODE_LEFT <> 'masterID' AND STG.SOURCE_CODE_RIGHT = 'masterID'
                    GROUP BY  N1.NID, N2.NID
                    UNION ALL
                    SELECT  N2.NID NID_L, N1.NID NID_R
                    FROM """ + schema + """.""" + stage_table + """ STG
                    JOIN """ + schema + """.""" + node_table + """ N1 ON STG.SOURCE_CODE_LEFT = N1.SOURCE_CODE AND STG.KEY_LEFT = N1.SOURCE_KEY
                    JOIN """ + schema + """.""" + node_table + """ N2 ON STG.KEY_RIGHT = CAST(N2.NID AS VARCHAR(8000))
                    WHERE STG.SOURCE_CODE_LEFT  <>  'masterID' AND STG.SOURCE_CODE_RIGHT = 'masterID'
                    GROUP BY  N1.NID, N2.NID
                    ) stg;                    
                    """
        executeQuery(db_engine, sqlQuery)


    except Exception as e:
        errorStr = 'ERROR (create_new_edge_table): ' + str(e)
        print(errorStr)
        raise


def repopulate_edge(db_engine, schema, edge_table, prst_stage_table, node_table):
    try:
        # insert statement
        sqlQuery = """DROP TABLE IF EXISTS """ + schema + """.""" + edge_table + """;"""
        executeQuery(db_engine, sqlQuery)

        sqlQuery = """
        CREATE TABLE """ + schema + """.""" + edge_table + """ (NID_L, NID_R, CREATE_DATE) AS
        SELECT NID_L, NID_R, MIN(CREATE_DATE) CREATE_DATE 
        FROM (
            SELECT  N1.NID NID_L, N2.NID NID_R, MIN(STG.CREATE_DATE) CREATE_DATE
            FROM """ + schema + """.""" + prst_stage_table+ """ STG
            JOIN """ + schema + """.""" + node_table + """ N1 ON STG.SOURCE_CODE_LEFT = N1.SOURCE_CODE AND STG.KEY_LEFT = N1.SOURCE_KEY
            JOIN """ + schema + """.""" + node_table + """ N2 ON STG.SOURCE_CODE_RIGHT = N2.SOURCE_CODE AND STG.KEY_RIGHT = N2.SOURCE_KEY
            WHERE STG.SOURCE_CODE_LEFT <> 'masterID' AND STG.SOURCE_CODE_RIGHT <> 'masterID'
            GROUP BY  N1.NID, N2.NID
            UNION ALL
            SELECT  N2.NID NID_L, N1.NID NID_R, MIN(STG.CREATE_DATE) CREATE_DATE
            FROM """ + schema + """.""" + prst_stage_table+ """ STG
            JOIN """ + schema + """.""" + node_table + """ N1 ON STG.SOURCE_CODE_LEFT = N1.SOURCE_CODE AND STG.KEY_LEFT = N1.SOURCE_KEY
            JOIN """ + schema + """.""" + node_table + """ N2 ON STG.SOURCE_CODE_RIGHT = N2.SOURCE_CODE AND STG.KEY_RIGHT = N2.SOURCE_KEY
            WHERE STG.SOURCE_CODE_LEFT <> 'masterID' AND STG.SOURCE_CODE_RIGHT <> 'masterID'
            GROUP BY  N1.NID, N2.NID
            UNION ALL
            SELECT  N1.NID NID_L, N2.NID NID_R, MIN(STG.CREATE_DATE) CREATE_DATE
            FROM """ + schema + """.""" + prst_stage_table+ """ STG
            JOIN """ + schema + """.""" + node_table + """ N1 ON STG.KEY_LEFT = CAST(N1.NID AS VARCHAR(8000))
            JOIN """ + schema + """.""" + node_table + """ N2 ON STG.SOURCE_CODE_RIGHT = N2.SOURCE_CODE AND STG.KEY_RIGHT = N2.SOURCE_KEY
            WHERE STG.SOURCE_CODE_LEFT = 'masterID' AND STG.SOURCE_CODE_RIGHT <> 'masterID'
            GROUP BY  N1.NID, N2.NID
            UNION ALL
            SELECT  N2.NID NID_L, N1.NID NID_R, MIN(STG.CREATE_DATE) CREATE_DATE
            FROM """ + schema + """.""" + prst_stage_table+ """ STG
            JOIN """ + schema + """.""" + node_table + """ N1 ON STG.KEY_LEFT =  CAST(N1.NID AS VARCHAR(8000))
            JOIN """ + schema + """.""" + node_table + """ N2 ON STG.SOURCE_CODE_RIGHT = N2.SOURCE_CODE AND STG.KEY_RIGHT = N2.SOURCE_KEY
            WHERE STG.SOURCE_CODE_LEFT = 'masterID' AND STG.SOURCE_CODE_RIGHT <> 'masterID'
            GROUP BY  N1.NID, N2.NID
            UNION ALL
            SELECT  N1.NID NID_L, N2.NID NID_R, MIN(STG.CREATE_DATE) CREATE_DATE
            FROM """ + schema + """.""" + prst_stage_table+ """ STG
            JOIN """ + schema + """.""" + node_table + """ N1 ON STG.SOURCE_CODE_LEFT = N1.SOURCE_CODE AND STG.KEY_LEFT = N1.SOURCE_KEY
            JOIN """ + schema + """.""" + node_table + """ N2 ON STG.KEY_RIGHT =  CAST(N2.NID AS VARCHAR(8000))
            WHERE STG.SOURCE_CODE_LEFT <> 'masterID' AND STG.SOURCE_CODE_RIGHT = 'masterID'
            GROUP BY  N1.NID, N2.NID
            UNION ALL
            SELECT  N2.NID NID_L, N1.NID NID_R, MIN(STG.CREATE_DATE) CREATE_DATE
            FROM """ + schema + """.""" + prst_stage_table+ """ STG
            JOIN """ + schema + """.""" + node_table + """ N1 ON STG.SOURCE_CODE_LEFT = N1.SOURCE_CODE AND STG.KEY_LEFT = N1.SOURCE_KEY
            JOIN """ + schema + """.""" + node_table + """ N2 ON STG.KEY_RIGHT = CAST(N2.NID AS VARCHAR(8000))
            WHERE STG.SOURCE_CODE_LEFT  <>  'masterID' AND STG.SOURCE_CODE_RIGHT = 'masterID'
            GROUP BY  N1.NID, N2.NID
            ) STG
            GROUP BY NID_L, NID_R;
            """

        executeQuery(db_engine, sqlQuery)

    except Exception as e:
        errorStr = 'ERROR (repopulate_edge): ' + str(e)
        print(errorStr)
        raise


def insert_node_table(dbEngine, schema, node_table, stage_table, current_datetime):
    """This function appends new node into node table that has nid as a identity column"""
    try:
        sqlQuery = """
        INSERT INTO """ + schema + """.""" + node_table + """ (SOURCE_CODE, SOURCE_KEY, CREATE_DATE, MASTER_FLAG)
        SELECT
             SOURCE_CODE, SOURCE_KEY,  CAST('""" + current_datetime + """' as DATETIME) CREATE_DATE, FALSE AS MASTER_FLAG
             FROM (
                SELECT DISTINCT SOURCE_CODE, SOURCE_KEY
                FROM (
                       SELECT SOURCE_CODE_LEFT SOURCE_CODE, KEY_LEFT SOURCE_KEY
                      FROM """ + schema + """.""" + stage_table + """
                      WHERE SOURCE_CODE_LEFT <>'masterID'
                      UNION ALL
                      SELECT SOURCE_CODE_RIGHT SOURCE_CODE, KEY_RIGHT SOURCE_KEY
                      FROM """ + schema + """.""" + stage_table + """
                      WHERE SOURCE_CODE_RIGHT <>'masterID'
                ) A
             ) STG
            WHERE NOT EXISTS (
            SELECT 1
            FROM """ + schema + """.""" + node_table + """ N
            WHERE N.SOURCE_CODE = STG.SOURCE_CODE
            AND N.SOURCE_KEY = STG.SOURCE_KEY
            );    
        """

        executeQuery(dbEngine, sqlQuery)

    except Exception as e:
        errorStr = 'ERROR (insert_node_table): ' + str(e)
        print(errorStr)
        raise


def insert_edge_table(db_engine, schema, edge_table, new_edge_table, current_datetime):
    """This function appends new_edge table to edge where edge are not exists"""
    try:

        sqlQuery = """
            INSERT INTO """ + schema + """.""" + edge_table + """ (NID_L, NID_R, CREATE_DATE)       
            SELECT NE.*, cast('""" + current_datetime + """' as DATETIME) CREATE_DATE
            FROM   """ + schema + """.""" + new_edge_table + """ NE
            WHERE NOT EXISTS (
                SELECT 1
                FROM  """ + schema + """.""" + edge_table + """  E 
                WHERE NE.NID_L = E.NID_L 
                AND NE.NID_R = E.NID_R
            )
        """

        executeQuery(db_engine, sqlQuery)

    except Exception as e:
        errorStr = 'ERROR (insert_edge_table): ' + str(e)
        print(errorStr)
        raise


def insert_prst_stage_table(db_engine, schema, stage_table, prst_stage_table, current_datetime):
    """This function appends stage_table data to prst_stage_table"""
    try:
        sqlQuery = """INSERT INTO """ + schema + """.""" + prst_stage_table + """ ( SOURCE_CODE_LEFT, KEY_LEFT, SOURCE_CODE_RIGHT, KEY_RIGHT, CREATE_DATE)
        SELECT SOURCE_CODE_LEFT, KEY_LEFT, SOURCE_CODE_RIGHT, KEY_RIGHT, CAST('""" + current_datetime + """' AS DATETIME) CREATE_DATE
        FROM """ + schema + """.""" + stage_table + """;"""

        executeQuery(db_engine, sqlQuery)

    except Exception as e:
        errorStr = 'ERROR (insert_prst_stage_table): ' + str(e)
        print(errorStr)
        raise


def loop_master_table(db_engine, schema, master_table, edge_table, current_datetime, fullrun=False):
    try:
        print(('||-----BEGIN LOOP: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        while True:
            print('||-----')
            print(('||-----Re-creating temp_master from master and edges: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))

            sqlQuery = """DROP TABLE IF EXISTS """ + schema + """.TEMP_MASTER;"""
            executeQuery(db_engine, sqlQuery)

            if fullrun is False:
                # this will be run most of the time
                sqlQuery = """CREATE TABLE """ + schema + """.temp_master (MASTER_ID, NID, CREATE_DATE) AS                     
                  SELECT  MIN(M.MASTER_ID) AS MASTER_ID,  L.NID_R AS NID, CAST('""" + current_datetime + """' AS DATETIME) CREATE_DATE
                  FROM """ + schema + """.""" + edge_table + """ L,  
                    """ + schema + """.""" + master_table + """ M   
                  WHERE M.NID = L.NID_L
                   AND M.MASTER_ID <  L.NID_R 
                  GROUP BY  L.NID_R;
                """
            else:
                # when back out data and rerun, create_date would be set from the master table instead of the current date
                sqlQuery = """
                  CREATE TABLE """ + schema + """.temp_master (MASTER_ID, NID, CREATE_DATE) AS                                      
                  SELECT  MIN(M.MASTER_ID) AS MASTER_ID,  L.NID_R AS NID, MIN(M.CREATE_DATE) CREATE_DATE  
                  FROM """ + schema + """.""" + edge_table + """ L,  
                         """ + schema + """.""" + master_table + """ M   
                  WHERE M.NID = L.NID_L
                   AND M.MASTER_ID <  L.NID_R 
                  GROUP BY  L.NID_R;"""

            executeQuery(db_engine, sqlQuery)

            print(('||-----Deleting disqualified edges from master by comparing with temp_master: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            sqlQuery = """
                            DELETE FROM """ + schema + """.""" + master_table + """  
                            USING """ + schema + """.TEMP_MASTER
                            WHERE """ + master_table + """.NID = TEMP_MASTER.NID
                            AND """ + master_table + """.MASTER_ID > TEMP_MASTER.MASTER_ID
                        """
            executeQuery(db_engine, sqlQuery)

            print(('||-----Check stop condition: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
            sqlQuery = """DROP TABLE IF EXISTS """ + schema + """.TEMP_MASTER_INSERT;"""
            executeQuery(db_engine, sqlQuery)
            sqlQuery = """
            CREATE TABLE """ + schema + """.TEMP_MASTER_INSERT (MASTER_ID, NID, CREATE_DATE) AS   
            SELECT MASTER_ID, NID, CREATE_DATE
            FROM """ + schema + """.TEMP_MASTER TM
            WHERE NOT EXISTS (SELECT 1 
                    FROM """ + schema + """.""" + master_table + """ M
                    WHERE   M.NID = TM.NID  
                    AND     M.MASTER_ID = TM.MASTER_ID); """
            executeQuery(db_engine, sqlQuery)

            # set to STOP if no more row to insert
            sqlQuery = """select count(*) as count from """ + schema + """.TEMP_MASTER_INSERT"""
            _ = pd.read_sql(sqlQuery, db_engine)
            _insert_row_count = _['count'][0]

            if _insert_row_count == 0:
                stop = True
            else:
                stop = False

            if not stop:
                print(('||-----Adding more qualified edges into master: ' + datetime.datetime.now().strftime( "%Y-%m-%d %H:%M:%S")))
                sqlQuery = """INSERT INTO """ + schema + """.""" + master_table + """ (MASTER_ID, NID, CREATE_DATE)
                            SELECT MASTER_ID, NID, CREATE_DATE FROM """ + schema + """.TEMP_MASTER_INSERT;"""
                executeQuery(db_engine, sqlQuery)

            if stop:
                sqlQuery = """DROP TABLE IF EXISTS """ + schema + """.TEMP_MASTER;"""
                executeQuery(db_engine, sqlQuery)
                sqlQuery = """DROP TABLE IF EXISTS """ + schema + """.TEMP_MASTER_INSERT;"""
                executeQuery(db_engine, sqlQuery)

                print('||-----')
                print(('||-----END LOOP- Stop condition met: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
                return

    except Exception as e:
        errorStr = 'ERROR (loop_master_table): ' + str(e)
        print(errorStr)
        raise


def update_master_table(db_engine, schema, master_table, new_edge_table, edge_table, current_datetime):
    """This function contains main logic that maintain master_id for all the given node"""
    try:
        print(('||-----Inserting new edges into master: ' + datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")))
        sqlQuery = """
        INSERT INTO """ + schema + """.""" + master_table + """ (MASTER_ID, NID, CREATE_DATE) 
        SELECT  NID_L AS MASTER_ID, NID_R AS NID, cast('""" + current_datetime + """' as DATETIME) CREATE_DATE
        FROM  """ + schema + """.""" + new_edge_table + """ L
        WHERE NID_L < NID_R
        AND NOT EXISTS (
                SELECT 1
                FROM """ + schema + """.""" + master_table + """ M 
                WHERE M.MASTER_ID= L.NID_L AND M.NID = L.NID_R)
        GROUP BY NID_L, NID_R   
        """
        executeQuery(db_engine, sqlQuery)

        loop_master_table(db_engine, schema, master_table, edge_table, current_datetime, fullrun=False)

    except Exception as e:
        errorStr = 'ERROR (update_master_table): ' + str(e)
        print(errorStr)
        raise


def repopulate_master_table(db_engine, schema, master_table, edge_table):
    try:
        sqlQuery = """
            INSERT INTO """ + schema + """.""" + master_table + """ (MASTER_ID, NID, CREATE_DATE) 
            SELECT  NID_L AS MASTER_ID, NID_R AS NID, CREATE_DATE   
            FROM """ + edge_table + """ l
            WHERE NID_L < NID_R
        """
        executeQuery(db_engine, sqlQuery)

        loop_master_table(db_engine, schema, master_table, edge_table, current_datetime=None, fullrun=True)

    except Exception as e:
        errorStr = 'ERROR (repopulate_master_table): ' + str(e)
        print(errorStr)
        raise


def create_lkp_master(db_engine, schema, lkp_master_table, master_table, node_table):
    try:
        # insert both nid with master and master_id into lkp
        sqlQuery = """
                DROP TABLE IF EXISTS """ + schema + """.""" + lkp_master_table + """;"""
        executeQuery(db_engine, sqlQuery)
               
        sqlQuery = """
                CREATE TABLE """ + schema + """.""" + lkp_master_table + """ (MASTER_ID, SOURCE_CODE, SOURCE_KEY, NID, CREATE_DATE, ID_CHANGE_FLAG) AS       
                SELECT MASTER_ID, SOURCE_CODE, SOURCE_KEY, NID, CREATE_DATE, ID_CHANGE_FLAG 
                FROM (
                    SELECT M.MASTER_ID, N.SOURCE_CODE, N.SOURCE_KEY, M.NID, MIN(M.CREATE_DATE) AS CREATE_DATE, MAX(N.MASTER_FLAG) AS ID_CHANGE_FLAG
                    FROM  """ + schema + """.""" + master_table + """ M 
                    JOIN """ + schema + """.""" + node_table + """ N 
                    ON M.NID = N.NID  
                    GROUP BY  M.MASTER_ID, N.SOURCE_CODE, N.SOURCE_KEY, M.NID
                    UNION ALL
                    SELECT M.MASTER_ID, N.SOURCE_CODE, N.SOURCE_KEY, M.MASTER_ID AS NID, MIN(M.CREATE_DATE) AS CREATE_DATE, FALSE AS ID_CHANGE_FLAG
                    FROM """ + schema + """.""" + master_table + """ M 
                    JOIN """ + schema + """.""" + node_table + """ N
                    ON M.MASTER_ID = N.NID 
                    GROUP BY M.MASTER_ID, N.SOURCE_CODE, N.SOURCE_KEY
                ) A;
                """
        executeQuery(db_engine, sqlQuery)

    except Exception as e:
        errorStr = 'ERROR (create_lkp_master): ' + str(e)
        print(errorStr)
        raise


def drop_table(db_engine, schema, table):
    """This function drops a table"""
    try:
        sqlQuery = "DROP TABLE IF EXISTS {}.{};".format(schema, table)
        executeQuery(db_engine, sqlQuery)
    except Exception as e:
        errorStr = 'ERROR (drop_table): ' + str(e)
        print(errorStr)
        raise


def truncate_table(db_engine, schema, table):
    """This function truncates a table"""
    try:
        sqlQuery = "TRUNCATE TABLE {}.{};".format(schema, table)
        executeQuery(db_engine, sqlQuery)
    except Exception as e:
        errorStr = 'ERROR (drop_table): ' + str(e)
        print(errorStr)
        raise


def delete_orphaned_node(db_engine, schema, edge_table, node_table):
    try:
        sqlQuery = """
                        DELETE FROM """ + schema + """.""" + node_table + """ 
                        WHERE NOT EXISTS (
                            SELECT 1 FROM  
                            ( SELECT NID_L NID FROM """ + schema + """.""" + edge_table + """ 
                              UNION ALL 
                              SELECT NID_R NID FROM """ + schema + """.""" + edge_table + """ 
                            ) E
                            WHERE  NODE.NID = E.NID 
                        )   
                        """
        executeQuery(db_engine, sqlQuery)

    except Exception as e:
        errorStr = 'ERROR (delete_orphaned_node): ' + str(e)
        print(errorStr)
        raise


def update_node_master_flag(dbEngine, schema, master_table, node_table):
    try:
        sqlQuery = """
        UPDATE """ + schema + """.""" + node_table + """ n
        SET master_flag = TRUE 
        WHERE n.master_flag = FALSE 
        AND EXISTS ( select 1 from """ + schema + """.""" + master_table + """ m where m.master_id = n.nid )
        """
        executeQuery(dbEngine, sqlQuery)

    except Exception as e:
        errorStr = 'ERROR (update_node_master_flag): ' + str(e)
        print(errorStr)
        raise




