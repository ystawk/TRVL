CREATE OR REPLACE PROCEDURE MARTECH_LOAD."SP_DMC_BESTING"("P_SCHEMA_NAME" VARCHAR(16777216), "P_TABLE_NAME" VARCHAR(16777216), "P_NATURAL_KEY" VARCHAR(16777216), "P_GENERATE_SURR_KEY" VARCHAR(16777216), "P_SURROGATE_KEY" VARCHAR(16777216), "P_ORDER_BY_COLS" VARCHAR(16777216), "P_PARTITION_BY_COLS" VARCHAR(16777216), "P_RETAIN_COL_LIST" VARCHAR(16777216), "P_SOURCE_DATA_2_BEST" VARCHAR(16777216), "P_REPLACE_EXISTING" VARCHAR(16777216), "P_TRUNCATE" VARCHAR(16777216), "P_ID_CHANGE_TABLE" VARCHAR(16777216), "P_INDIV_ID_CHANGE_COL" VARCHAR(16777216), "P_ADD_ID_CHANGE_COL" VARCHAR(16777216), "P_HOUSE_ID_CHANGE_COL" VARCHAR(16777216), "P_SITE_ID_CHANGE_COL" VARCHAR(16777216), "P_COPY_IND" VARCHAR(16777216), "P_DROP_STG_TABLES" VARCHAR(16777216), "P_DEBUG" VARCHAR(16777216), "P_PID" VARCHAR(16777216), "P_CLIENT_PROJECT_ID" VARCHAR(16777216), "P_FILENAME" VARCHAR(16777216), "P_SCHEMA_STG" VARCHAR(16777216))
RETURNS VARCHAR(16777216)
LANGUAGE JAVASCRIPT
EXECUTE AS OWNER
AS '

//2023-01-11 add P_SCHEMA_STG for default schema of below TR tables
/*
v_stg_dedupe_tbl
v_stg_dedupe_tbl_b
v_stg_dedupe_tbl_b1
v_stg_gen_skey
v_stg_idc_tbl1
v_tmp_stg_dedupe_tbl_sk
v_stg_insert_tbl_new
*/

//add new parameter P_SCHEMA_STG for stg tr tables
//if P_SCHEMA_STG not specify, still use main schema P_SCHEMA_NAME
var v_stg_schema
if (P_SCHEMA_STG.trim() != '''' && P_SCHEMA_STG.toLowerCase() != null && P_SCHEMA_STG.toLowerCase() != ''null'' && (P_SCHEMA_STG.trim()).length != 0 && P_SCHEMA_STG.toLowerCase() != ''none'' )
{
	v_stg_schema = P_SCHEMA_STG
}
else
{
	v_stg_schema = P_SCHEMA_NAME
}

var v_sql =  '''';var v_rt = 0;var v_col_list =  '''';var v_sql_insert =  '''';var v_sql_full =  '''';
var v_stg_dedupe_tbl =  '''';var v_stg_dedupe_tbl_b =  '''';var v_stg_dedupe_tbl_b1 =  '''';var v_stg_gen_skey =  '''';var v_stg_idc_tbl1 =  '''';var v_tmp_stg_dedupe_tbl_sk =  '''';var v_stg_insert_tbl =  '''';
var v_stg_insert_tbl_new =  '''';var v_cnt = 0;var v_rows_affected = 0;var v_seq_id = 0;var v_process_id = 0;
var v_pct = 0;var v_btcnt2 = 0;var v_stgcnt2 = 0;var v_id_chg_tbl_cnt = 0;var v_i = 0;var v_retain_curr_col =  '''';var v_retain_str =  '''';var v_nat_updtstr =  '''';var v_nat_delstr =  '''';
var v_rebuild_threshold =  '''';var v_id_chg_indv =  '''';var v_id_chg_hhld =  '''';var v_id_chg_addr =  '''';var v_id_chg_site =  '''';var v_cr =  '''';v_rebuild_threshold = 10;v_seq_id = 0;
var v_err = ''''; var v_str ='''';
var V_ORDER_BY_COLS = P_ORDER_BY_COLS.replace(/''/g, ''"'');
     
//throw V_ORDER_BY_COLS;
// CREATE LOG TABLE IF NOT EXISTS
//var v_sql = "CREATE TABLE IF NOT EXISTS " + v_stg_schema + ".dba_partitioning_log_table(process_id varchar(50) NOT NULL,seq_id bigint NOT NULL ,part_sql varchar(65535) ,base_table varchar(255) ,done character(1) ,rows_affected bigint ,insert_date timestamp ,update_date timestamp ,Errormessage varchar(500) ,pid varchar(128) ,client_project_id varchar(128) ,filename varchar(128) )";
var v_sql = "CREATE TABLE IF NOT EXISTS " + v_stg_schema + ".dba_partitioning_log_table(process_id varchar(50) NOT NULL,seq_id bigint NOT NULL ,part_sql varchar(65535) ,base_table varchar(255) ,done character(1) ,rows_affected bigint ,insert_date timestamp ,update_date timestamp ,Errormessage varchar(500) ,pid varchar(128) ,client_project_id varchar(128) ,filename varchar(128) )";
var stmt = snowflake.createStatement( {sqlText: v_sql} );
var resultSet = stmt.execute();

// CHECK WHETHER THERE ARE UNPROCESSED RECORDS ARE IN META TABLE
var sql_command = "SELECT count(*) from " + v_stg_schema + ".dba_partitioning_log_table where upper(base_table) = ''" + P_TABLE_NAME.toUpperCase()  +"'' and lower(done)=''n'' ";
var stmt = snowflake.createStatement( {sqlText: sql_command} );
var resultSet = stmt.execute();
resultSet.next();
//v_cnt = resultSet.getColumnValue(1);
var v_cnt = 0;
var v_err = "\\n ( >> ################################################################################################)  \\n " +
            "   Found unprocessed records in meta table. This process will stop here. Please verify log table) \\n" +
            "   SELECT * from " + v_stg_schema + ".dba_partitioning_log_table where upper(base_table) = ''" + P_TABLE_NAME.toUpperCase() + "'' and upper(done)=''N'' \\n" +
            "   ( >> ################################################################################################) \\n" +
            "   FOR Base Table -- ''" + P_TABLE_NAME + "''\\n";
if (v_cnt == 0)
  {
  // GENERATE PROCESS_ID
  var sql_command = "select to_char(current_timestamp, ''yyyymmddhhmiss'' ) ";
  var stmt = snowflake.createStatement( {sqlText: sql_command} );
  var resultSet = stmt.execute();
  resultSet.next();
  v_process_id = resultSet.getColumnValue(1);
  v_stg_dedupe_tbl =  P_TABLE_NAME + ''___sp__daily_dedupe_tbl'';
  v_stg_dedupe_tbl_b = P_TABLE_NAME + ''___sp__daily_dedupe_tbl_b'';
  v_stg_dedupe_tbl_b1 = P_TABLE_NAME + ''___sp__daily_dedupe_tbl_b1'';
  v_stg_gen_skey = P_TABLE_NAME + ''___sp__daily_gen_skey_tbl'';
  v_stg_idc_tbl1 = P_TABLE_NAME + ''___sp__daily_idc1_tbl'';
  v_tmp_stg_dedupe_tbl_sk = P_TABLE_NAME + ''___sp__daily_dedupe_tbl_sk'';
  v_stg_insert_tbl = P_TABLE_NAME + ''___sp__daily_insert_tbl'';
  v_stg_insert_tbl_new = P_TABLE_NAME + ''___sp__daily_insert_tbl_new'';

  // CHECK WHETHER BASE TABLE EXISTS
  var sql_command = "SELECT count(*) from information_schema.tables where upper(table_schema) = ''" + P_SCHEMA_NAME.toUpperCase() + "'' and upper(table_name) = ''" + P_TABLE_NAME.toUpperCase() +"''" ;
  var stmt = snowflake.createStatement( {sqlText: sql_command} );
  var resultSet = stmt.execute();
  resultSet.next();
  var v_cnt = resultSet.getColumnValue(1);
  v_err = "BASE TABLE - "+P_TABLE_NAME.toUpperCase()+" - DOES NOT EXISTS";
  if (v_cnt == 0)
      throw v_err;

  // CHECK WHETHER STAGE TABLE EXISTS
  var sql_command = "SELECT count(*) from information_schema.tables where upper(table_schema) = ''" + v_stg_schema.toUpperCase() + "'' and upper(table_name) = ''" + v_stg_insert_tbl.toUpperCase() +"''" ;
  var stmt = snowflake.createStatement( {sqlText: sql_command} );
  var resultSet = stmt.execute();
  resultSet.next();
  var v_cnt = resultSet.getColumnValue(1);
  v_err = "STAGE TABLE - "+v_stg_insert_tbl.toUpperCase()+" - DOES NOT EXISTS";
  if (v_cnt == 0)
      throw v_err;

  // CHECK WHETHER ID CHANGE TABLE EXISTS
  if (P_ID_CHANGE_TABLE.trim() != '''' && P_ID_CHANGE_TABLE.length != 0  && P_ID_CHANGE_TABLE.toLowerCase() != ''none'' )
  {
    var sql_command = "SELECT count(*) from information_schema.tables where upper(table_schema) = ''" + P_SCHEMA_NAME.toUpperCase() + "'' and upper(table_name) = ''" + P_ID_CHANGE_TABLE.toUpperCase() +"''" ;
    var stmt = snowflake.createStatement( {sqlText: sql_command} );
    var resultSet = stmt.execute();
    resultSet.next();
    v_cnt = resultSet.getColumnValue(1);
    v_err = "ID CHANGE TABLE - "+P_ID_CHANGE_TABLE.toUpperCase()+" - DOES NOT EXISTS";
    if (v_cnt == 0)
        throw v_err;

    // CHECK WHETHER ID CHANGE COLUMNS EXISTS
    if ((P_INDIV_ID_CHANGE_COL.trim() != '''' && P_INDIV_ID_CHANGE_COL.length != 0  && P_INDIV_ID_CHANGE_COL.toLowerCase() != ''none'' )
    || (P_HOUSE_ID_CHANGE_COL.trim() != '''' && P_HOUSE_ID_CHANGE_COL.length != 0  && P_HOUSE_ID_CHANGE_COL.toLowerCase() != ''none'' )
    || (P_ADD_ID_CHANGE_COL.trim() != '''' && P_ADD_ID_CHANGE_COL.length != 0  && P_ADD_ID_CHANGE_COL.toLowerCase() != ''none'' )
    || (P_SITE_ID_CHANGE_COL.trim() != '''' && P_SITE_ID_CHANGE_COL.length != 0  && P_SITE_ID_CHANGE_COL.toLowerCase() != ''none'' ))
    {
      v_str = '''';
      if (P_INDIV_ID_CHANGE_COL.trim() != '''' && P_INDIV_ID_CHANGE_COL.length != 0 && P_INDIV_ID_CHANGE_COL.toLowerCase() != ''none'' && P_INDIV_ID_CHANGE_COL.toLowerCase() != ''null'' && P_INDIV_ID_CHANGE_COL.toLowerCase() != null)
          v_str = P_INDIV_ID_CHANGE_COL;
      if (P_ADD_ID_CHANGE_COL.trim() != '''' && P_ADD_ID_CHANGE_COL.length != 0  && P_ADD_ID_CHANGE_COL.toLowerCase() != ''none'' && P_ADD_ID_CHANGE_COL.toLowerCase() != ''null'' && P_ADD_ID_CHANGE_COL.toLowerCase() != null )
      {
          if (v_str.length != 0)
              v_str = v_str + ",";
          v_str = v_str + P_ADD_ID_CHANGE_COL;}
      if (P_HOUSE_ID_CHANGE_COL.trim() != '''' && P_HOUSE_ID_CHANGE_COL.length != 0  && P_HOUSE_ID_CHANGE_COL.toLowerCase() != ''none'' && P_HOUSE_ID_CHANGE_COL.toLowerCase() != ''null'' && P_HOUSE_ID_CHANGE_COL.toLowerCase() != null )
      {
          if (v_str.length != 0)
              v_str = v_str + ",";
          v_str = v_str + P_HOUSE_ID_CHANGE_COL;}
      if (P_SITE_ID_CHANGE_COL.trim() != '''' && P_SITE_ID_CHANGE_COL.length != 0  && P_SITE_ID_CHANGE_COL.toLowerCase() != ''none'' && P_SITE_ID_CHANGE_COL.toLowerCase() != ''null'' && P_SITE_ID_CHANGE_COL.toLowerCase() != null )
      {
          if (v_str.length != 0)
              v_str = v_str + ",";
          v_str = v_str + P_SITE_ID_CHANGE_COL;}

      var res = v_str.split(",");
      var v_nat_string = '''';
      for (var i = 0; i < res.length; i++)
      {
        v_id_chg_indv = res[i] ;
        var sql_command = "SELECT count(*) from information_schema.columns where upper(table_schema) = ''" + P_SCHEMA_NAME.toUpperCase() + "'' and upper(table_name) = ''" + P_TABLE_NAME.toUpperCase()  +"'' and upper(column_name) = ''" + v_id_chg_indv.toUpperCase() +"''" ;
        var stmt = snowflake.createStatement( {sqlText: sql_command} );
        var resultSet = stmt.execute();
        resultSet.next();
        v_cnt = resultSet.getColumnValue(1);
        var v_err = "ID CHANGE COLUMN - " + v_id_chg_indv + " - DOES NOT EXISTS in -- " + P_TABLE_NAME;
        if (v_cnt == 0)
            throw v_err;

        var sql_command = "SELECT count(*) from information_schema.columns where upper(table_schema) = ''" + v_stg_schema.toUpperCase() + "'' and upper(table_name) = ''" + v_stg_insert_tbl.toUpperCase()  +"'' and upper(column_name) = ''" + v_id_chg_indv.toUpperCase() +"''" ;
        var stmt = snowflake.createStatement( {sqlText: sql_command} );
        var resultSet = stmt.execute();
        resultSet.next();
        v_cnt = resultSet.getColumnValue(1);
        var v_err = "ID CHANGE COLUMN - " + v_id_chg_indv + " - DOES NOT EXISTS in -- " + v_stg_insert_tbl;
        if (v_cnt == 0)
            throw v_err;
      }
     }

   }
  //  PREPARE WHERE CLAUSE FOR NATURAL KEY JOIN STRING
  var res = P_NATURAL_KEY.split(",");
  var v_nat_updtstr = '''';
  for (var i = 0; i < res.length; i++) {
    v_nat_updtstr = v_nat_updtstr + " and " + v_stg_schema+ "." + v_stg_insert_tbl + "." + res[i]  + " = tgt." +res[i];
  }
  v_nat_updtstr = v_nat_updtstr.substring(5,v_nat_updtstr.length);

  //  PREPARE WHERE CLAUSE FOR NATURAL KEY DELETE STRING
  var res = P_NATURAL_KEY.split(",");
  var v_nat_delstr = '''';
  for (var i = 0; i < res.length; i++) {
    v_nat_delstr = v_nat_delstr + " and " + P_SCHEMA_NAME + "." + P_TABLE_NAME + "." + res[i]  + " = tgt." +res[i];
  }
  v_nat_delstr = v_nat_delstr.substring(5,v_nat_delstr.length);

  //  PREPARE JOIN CLAUSE FOR RETAIN COL LIST STRING
  var res = P_RETAIN_COL_LIST.split(",");
  var v_retain_str = '''';
  for (var i = 0; i < res.length; i++) {
    v_retain_str = v_retain_str + "," + res[i] + " = tgt." + res[i];
  }
  v_retain_str = v_retain_str.substring(1,v_retain_str.length);

  if ( P_COPY_IND.toLowerCase() == ''y'')
  {
    v_sql = "drop table if exists " + P_SCHEMA_NAME + "." + P_TABLE_NAME + ";";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "alter table "+v_stg_schema+"."+v_stg_insert_tbl + " rename to "+v_stg_schema+"." + P_TABLE_NAME + ";";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();
  }
  if ( P_COPY_IND.toLowerCase() != ''y'')
  {
    //#################################################################################################################
    // DROP TEMP TABLES
    v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_dedupe_tbl + ";";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_dedupe_tbl_b + ";";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_dedupe_tbl_b1 + ";";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_gen_skey + ";";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_idc_tbl1 + ";";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "drop table if exists " + v_stg_schema + "." + v_tmp_stg_dedupe_tbl_sk + ";";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_insert_tbl_new + ";";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();
    //#################################################################################################################
    // CREATE EMPTY TABLES
    v_sql = "create TRANSIENT  table " + v_stg_schema + "." + v_stg_dedupe_tbl + " as select * from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " limit 0; ";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "create TRANSIENT table " + v_stg_schema + "." + v_stg_dedupe_tbl_b + " as select * from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " limit 0; ";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "create TRANSIENT table " + v_stg_schema + "." + v_stg_dedupe_tbl_b1 + " as select * from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " limit 0; ";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "create TRANSIENT table " + v_stg_schema + "." + v_stg_gen_skey + " as select *,cast(null as BIGINT) as rn_dba from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " limit 0; ";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "create TRANSIENT table " + v_stg_schema + "." + v_stg_idc_tbl1 + " as select * from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " limit 0; ";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "create TRANSIENT table " + v_stg_schema + "." + v_tmp_stg_dedupe_tbl_sk + " as select * from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " limit 0; ";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "create TRANSIENT table " + v_stg_schema + "." + v_stg_insert_tbl_new + " as select * from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " limit 0; ";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();
    //#################################################################################################################
    //  PULL BASE TABLE COLUMNS
    v_col_list = '''';
    v_sql = "select column_name from  information_schema.columns where upper(TABLE_NAME) = ''" + P_TABLE_NAME.toUpperCase() + "'' and upper(TABLE_SCHEMA) = ''" + P_SCHEMA_NAME.toUpperCase() + "'' ORDER BY ORDINAL_POSITION";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();
    while (resultSet.next())  {
        v_col_list += '',''+resultSet.getColumnValue(1);
        }
    v_col_list = v_col_list.substring(1,v_col_list.length);

    //#################################################################################################################
    //  DEDUPE STAGE TABLE
    v_sql = "insert into " + v_stg_schema + "." + v_tmp_stg_dedupe_tbl_sk + " (" + v_col_list + ") select " + v_col_list + " FROM ( SELECT * , ROW_NUMBER() OVER( PARTITION BY " + P_PARTITION_BY_COLS + " ORDER BY " + V_ORDER_BY_COLS + ") rn_dba_col FROM  " + v_stg_schema + "." + v_stg_insert_tbl + " ) AA WHERE AA.rn_dba_col = 1;" ;
	
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
	var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "truncate table " + v_stg_schema + "." + v_stg_insert_tbl  +  " ;";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    v_sql = "insert into " + v_stg_schema + "." + v_stg_insert_tbl + " (" + v_col_list + ")  select " + v_col_list + "  from  " + v_stg_schema + "." + v_tmp_stg_dedupe_tbl_sk + ";";
    v_seq_id = v_seq_id + 1 ;
    v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
            "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
    var stmt = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet = stmt.execute();

    //#################################################################################################################
    //  RETAIN COLUMN LIST PROCESS
    if (P_RETAIN_COL_LIST.trim() != '''' && P_RETAIN_COL_LIST.toLowerCase() != null && P_RETAIN_COL_LIST.toLowerCase() != ''null'' && (P_RETAIN_COL_LIST.trim()).length != 0 && P_RETAIN_COL_LIST.toLowerCase() != ''none'' )
    {
      v_sql ="UPDATE " + v_stg_schema + "." + v_stg_insert_tbl + " set " + v_retain_str + " from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " tgt where " + v_nat_updtstr + ";" ;
      var v_sql222222 = P_RETAIN_COL_LIST;
      //"UPDATE " + P_SCHEMA_NAME + "." + v_stg_insert_tbl + " set " + v_retain_str + " from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " tgt where " + v_nat_updtstr + ";" ;
      v_seq_id =v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();
    }
    //#################################################################################################################
    //  GENERATE SURROGATE KEY PROCESS
    if (P_GENERATE_SURR_KEY.toLowerCase() == ''y'' && P_SURROGATE_KEY.trim() != '''' && P_SURROGATE_KEY.toLowerCase() != null && P_SURROGATE_KEY.length != 0  && P_SURROGATE_KEY.toLowerCase() != ''none'' )
    {
      v_sql ="UPDATE " + v_stg_schema + "." + v_stg_insert_tbl + " set " + P_SURROGATE_KEY + "=tgt." + P_SURROGATE_KEY + " from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " tgt where " + v_nat_updtstr + ";" ;
      v_seq_id =v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();

      v_sql ="insert into " + v_stg_schema + "." + v_stg_gen_skey + " (" + v_col_list + ",rn_dba) select * from (SELECT  *,ROW_NUMBER() OVER(ORDER BY (select 1)) + (select coalesce(max(" + P_SURROGATE_KEY + "),0) from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + ")  rn_dba FROM " + v_stg_schema + "." + v_stg_insert_tbl + " where (" + P_SURROGATE_KEY + " is null or " + P_SURROGATE_KEY + "=0)) t;" ;
      v_seq_id =v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();

      v_sql ="UPDATE " + v_stg_schema + "." + v_stg_insert_tbl + " SET " + P_SURROGATE_KEY + "=tgt.rn_dba from " + v_stg_schema + "." + v_stg_gen_skey + " tgt where " + v_nat_updtstr + ";" ;
      v_seq_id =v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();
    }

    //#################################################################################################################
    //  START INDIV ID CHANGE PROCESS
    if (P_INDIV_ID_CHANGE_COL.trim() != '''' && P_INDIV_ID_CHANGE_COL.length != 0 && P_INDIV_ID_CHANGE_COL.toLowerCase() != ''none'' && P_INDIV_ID_CHANGE_COL.toLowerCase() != ''null'' && P_INDIV_ID_CHANGE_COL.toLowerCase() != null)
    { v_str = P_INDIV_ID_CHANGE_COL;
      var res = v_str.split(",");
      for (var i = 0; i < res.length; i++)
      {
        v_id_chg_indv = res[i] ;
        v_sql = "insert  into " + v_stg_schema + "." + v_stg_idc_tbl1 + "  (" + v_col_list + ") select SRC.* from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " SRC JOIN " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + "  IDC on ( SRC." + v_id_chg_indv + " = IDC.old_id  AND UPPER(IDC.ID_TYPE) = ''''I'''');";
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

        v_sql = "delete from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " WHERE EXISTS (SELECT 1 FROM " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " IDC WHERE ( " + P_TABLE_NAME + "." + v_id_chg_indv + " = IDC.old_id  AND UPPER(IDC.ID_TYPE) = ''''I'''' )) ;"  ;
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

      }
      for (var i = 0; i < res.length; i++)
      {
        v_id_chg_indv = res[i] ;
        v_sql = "update " + v_stg_schema + "." + v_stg_idc_tbl1   + " set " + v_id_chg_indv + "=idc.new_id from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " idc where " + v_stg_idc_tbl1 + "." + v_id_chg_indv + "=idc.old_id  AND UPPER(IDC.ID_TYPE) = ''''I'''' ;";
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

        v_sql = "update " + v_stg_schema + "." + v_stg_insert_tbl + " set " + v_id_chg_indv + "=idc.new_id from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " idc where " + v_stg_insert_tbl + "." + v_id_chg_indv + "=idc.old_id  AND UPPER(IDC.ID_TYPE) = ''''I'''' ;";
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

      }
    }

    //#################################################################################################################
    //  START ADDR ID CHANGE PROCESS
    if (P_ADD_ID_CHANGE_COL.trim() != '''' && P_ADD_ID_CHANGE_COL.length != 0 && P_ADD_ID_CHANGE_COL.toLowerCase() != ''none'' && P_ADD_ID_CHANGE_COL.toLowerCase() != ''null'' && P_ADD_ID_CHANGE_COL.toLowerCase() != null)
    { v_str = P_ADD_ID_CHANGE_COL.trim();
      var res = v_str.split(",");
      for (var i = 0; i < res.length; i++)
      {
        v_id_chg_indv = res[i] ;
        v_sql = "insert  into " + v_stg_schema + "." + v_stg_idc_tbl1 + "  (" + v_col_list + ") select SRC.* from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " SRC JOIN " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + "  IDC on ( SRC." + v_id_chg_indv + " = IDC.old_id  AND UPPER(IDC.ID_TYPE) = ''''A'''' );";
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

        v_sql = "delete from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " WHERE EXISTS (SELECT 1 FROM " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " IDC WHERE ( " + P_TABLE_NAME + "." + v_id_chg_indv + " = IDC.old_id  AND UPPER(IDC.ID_TYPE) = ''''A'''' )) ;"  ;
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

      }
      for (var i = 0; i < res.length; i++)
      {
        v_id_chg_indv = res[i] ;
        v_sql = "update " + v_stg_schema + "." + v_stg_idc_tbl1   + " set " + v_id_chg_indv + "=idc.new_id from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " idc where " + v_stg_idc_tbl1 + "." + v_id_chg_indv + "=idc.old_id  AND UPPER(IDC.ID_TYPE) = ''''A'''' ;";
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

        v_sql = "update " + v_stg_schema + "." + v_stg_insert_tbl + " set " + v_id_chg_indv + "=idc.new_id from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " idc where " + v_stg_insert_tbl + "." + v_id_chg_indv + "=idc.old_id  AND UPPER(IDC.ID_TYPE) = ''''A'''' ;";
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

      }
    }
    //#################################################################################################################
    //  START HHLD ID CHANGE PROCESS
    if (P_HOUSE_ID_CHANGE_COL.trim() != '''' && P_HOUSE_ID_CHANGE_COL.length != 0 && P_HOUSE_ID_CHANGE_COL.toLowerCase() != ''none'' && P_HOUSE_ID_CHANGE_COL.toLowerCase() != ''null'' && P_HOUSE_ID_CHANGE_COL.toLowerCase() != null)
    { v_str = P_HOUSE_ID_CHANGE_COL.trim();
      var res = v_str.split(",");
      for (var i = 0; i < res.length; i++)
      {
        v_id_chg_indv = res[i] ;
        v_sql = "insert  into " + v_stg_schema + "." + v_stg_idc_tbl1 + "  (" + v_col_list + ") select SRC.* from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " SRC JOIN " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + "  IDC on ( SRC." + v_id_chg_indv + " = IDC.old_id  AND UPPER(IDC.ID_TYPE) = ''''H'''' );";
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

        v_sql = "delete from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " WHERE EXISTS (SELECT 1 FROM " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " IDC WHERE ( " + P_TABLE_NAME + "." + v_id_chg_indv + " = IDC.old_id  AND UPPER(IDC.ID_TYPE) = ''''H'''' )) ;"  ;
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

      }
      for (var i = 0; i < res.length; i++)
      {
        v_id_chg_indv = res[i] ;
        v_sql = "update " + v_stg_schema + "." + v_stg_idc_tbl1   + " set " + v_id_chg_indv + "=idc.new_id from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " idc where " + v_stg_idc_tbl1 + "." + v_id_chg_indv + "=idc.old_id  AND UPPER(IDC.ID_TYPE) = ''''H'''' ;";
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

        v_sql = "update " + v_stg_schema + "." + v_stg_insert_tbl + " set " + v_id_chg_indv + "=idc.new_id from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " idc where " + v_stg_insert_tbl + "." + v_id_chg_indv + "=idc.old_id  AND UPPER(IDC.ID_TYPE) = ''''H'''' ;";
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

      }
    }
    //#################################################################################################################
    //  START SITE ID CHANGE PROCESS
    if (P_SITE_ID_CHANGE_COL.trim() != '''' && P_SITE_ID_CHANGE_COL.length != 0 && P_SITE_ID_CHANGE_COL.toLowerCase() != ''none'' && P_SITE_ID_CHANGE_COL.toLowerCase() != ''null'' && P_SITE_ID_CHANGE_COL.toLowerCase() != null)
    { v_str = P_SITE_ID_CHANGE_COL.trim();
      var res = v_str.split(",");
      for (var i = 0; i < res.length; i++)
      {
        v_id_chg_indv = res[i] ;
        v_sql = "insert  into " + v_stg_schema + "." + v_stg_idc_tbl1 + "  (" + v_col_list + ") select SRC.* from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " SRC JOIN " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + "  IDC on ( SRC." + v_id_chg_indv + " = IDC.old_id  AND UPPER(IDC.ID_TYPE) = ''''S'''' );";
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

        v_sql = "delete from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " WHERE EXISTS (SELECT 1 FROM " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " IDC WHERE ( " + P_TABLE_NAME + "." + v_id_chg_indv + " = IDC.old_id  AND UPPER(IDC.ID_TYPE) = ''''S'''' )) ;"  ;
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

      }
      for (var i = 0; i < res.length; i++)
      {
        v_id_chg_indv = res[i] ;
        v_sql = "update " + v_stg_schema + "." + v_stg_idc_tbl1   + " set " + v_id_chg_indv + "=idc.new_id from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " idc where " + v_stg_idc_tbl1 + "." + v_id_chg_indv + "=idc.old_id  AND UPPER(IDC.ID_TYPE) = ''''S'''' ;";
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();

        v_sql = "update " + v_stg_schema + "." + v_stg_insert_tbl + " set " + v_id_chg_indv + "=idc.new_id from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " idc where " + v_stg_insert_tbl + "." + v_id_chg_indv + "=idc.old_id  AND UPPER(IDC.ID_TYPE) = ''''S'''' ;";
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();
      }
    }
    //#################################################################################################################
    // SOURCE DATA TO BEST = N
    if (P_SOURCE_DATA_2_BEST.toLowerCase() == ''n'' )
    {
        if (P_TRUNCATE.toLowerCase() == ''y'' )
        {
          v_sql = ''truncate table '' + P_SCHEMA_NAME + ''.'' + P_TABLE_NAME + '';'';
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();
        }
        if (P_REPLACE_EXISTING.toLowerCase() == ''n'' )
        {
          v_sql = "insert into " + v_stg_schema + "." + v_stg_dedupe_tbl + ''  select '' + v_col_list +
          " FROM ( SELECT * , ROW_NUMBER() OVER( PARTITION BY " + P_PARTITION_BY_COLS + " ORDER BY " + V_ORDER_BY_COLS + " ) rn_dba_col " +
          " FROM ( select * from " + v_stg_schema + "." + v_stg_insert_tbl + " union all select * from " + v_stg_schema + "." + v_stg_idc_tbl1 + " ) bb) AA  WHERE AA.rn_dba_col = 1 ;" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();

          v_sql = "insert into " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " (" + v_col_list + ") select " + v_col_list + " from " + v_stg_schema + "." + v_stg_dedupe_tbl + ";" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();
        }
        if (P_REPLACE_EXISTING.toLowerCase() == ''y'' )
        {
          v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_dedupe_tbl  + ";" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();

          v_sql = "create table " + v_stg_schema + "." + v_stg_dedupe_tbl + " as select * FROM ( SELECT * , ROW_NUMBER() OVER( PARTITION BY " + P_PARTITION_BY_COLS + " ORDER BY " + V_ORDER_BY_COLS + ") rn_dba_col FROM ( select * from " + v_stg_schema + "." + v_stg_insert_tbl + "  union all select * from " + v_stg_schema + "." + v_stg_idc_tbl1 + ") bb) AA  WHERE AA.rn_dba_col = 1 ;" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();

          v_sql = "alter table " + v_stg_schema + "." + v_stg_dedupe_tbl + " drop column rn_dba_col;" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();
        }
    }
    //#################################################################################################################
    // SOURCE DATA TO BEST = Y
    if (P_SOURCE_DATA_2_BEST.toLowerCase() == ''y'' )
    {
      //#################################################################################################################
      //  START INDIV ID CHANGE PROCESS
      if (P_INDIV_ID_CHANGE_COL.trim() != '''' && P_INDIV_ID_CHANGE_COL.length != 0 && P_INDIV_ID_CHANGE_COL.toLowerCase() != ''none'' && P_INDIV_ID_CHANGE_COL.toLowerCase() != ''null'' && P_INDIV_ID_CHANGE_COL.toLowerCase() != null)
      { v_str = P_INDIV_ID_CHANGE_COL;
        var res = v_str.split(",");
        for (var i = 0; i < res.length; i++)
        {
          v_id_chg_indv = res[i] ;
          v_sql = "insert into " + v_stg_schema + "." + v_stg_idc_tbl1 + " (" + v_col_list + ") select SRC.* from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " SRC JOIN ( select distinct new_id  from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " WHERE  UPPER(ID_TYPE) = ''''I'''' ) IDC on ( SRC." + v_id_chg_indv + " = IDC.new_id  );" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();

          v_sql = "delete from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + "  WHERE EXISTS (SELECT 1 FROM ( select distinct new_id  from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " WHERE UPPER(ID_TYPE) = ''''I'''') IDC WHERE ( " + P_TABLE_NAME + "." + v_id_chg_indv + " = IDC.new_id ));" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();
        }
      }
      //#################################################################################################################
      //  START ADDR ID CHANGE PROCESS
      if (P_ADD_ID_CHANGE_COL.trim() != '''' && P_ADD_ID_CHANGE_COL.length != 0 && P_ADD_ID_CHANGE_COL.toLowerCase() != ''none'' && P_ADD_ID_CHANGE_COL.toLowerCase() != ''null'' && P_ADD_ID_CHANGE_COL.toLowerCase() != null)
      { v_str = P_ADD_ID_CHANGE_COL;
        var res = v_str.split(",");
        for (var i = 0; i < res.length; i++)
        {
          v_id_chg_indv = res[i] ;
          v_sql = "insert into " + v_stg_schema + "." + v_stg_idc_tbl1 + " (" + v_col_list + ") select SRC.* from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " SRC JOIN ( select distinct new_id  from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " WHERE  UPPER(ID_TYPE) = ''''I'''' ) IDC on ( SRC." + v_id_chg_indv + " = IDC.new_id  );" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();

          v_sql = "delete from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + "  WHERE EXISTS (SELECT 1 FROM ( select distinct new_id  from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " WHERE UPPER(ID_TYPE) = ''''I'''') IDC WHERE ( " + P_TABLE_NAME + "." + v_id_chg_indv + " = IDC.new_id ));" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();
        }
      }
      //#################################################################################################################
      //  START HHLD ID CHANGE PROCESS
      if (P_HOUSE_ID_CHANGE_COL.trim() != '''' && P_HOUSE_ID_CHANGE_COL.length != 0 && P_HOUSE_ID_CHANGE_COL.toLowerCase() != ''none'' && P_HOUSE_ID_CHANGE_COL.toLowerCase() != ''null'' && P_HOUSE_ID_CHANGE_COL.toLowerCase() != null)
      { v_str = P_HOUSE_ID_CHANGE_COL;
        var res = v_str.split(",");
        for (var i = 0; i < res.length; i++)
        {
          v_id_chg_indv = res[i] ;
          v_sql = "insert into " + v_stg_schema + "." + v_stg_idc_tbl1 + " (" + v_col_list + ") select SRC.* from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " SRC JOIN ( select distinct new_id  from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " WHERE  UPPER(ID_TYPE) = ''''I'''' ) IDC on ( SRC." + v_id_chg_indv + " = IDC.new_id  );" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();

          v_sql = "delete from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + "  WHERE EXISTS (SELECT 1 FROM ( select distinct new_id  from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " WHERE UPPER(ID_TYPE) = ''''I'''') IDC WHERE ( " + P_TABLE_NAME + "." + v_id_chg_indv + " = IDC.new_id ));" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();
        }
      }
      //#################################################################################################################
      //  START SITE ID CHANGE PROCESS
      if (P_SITE_ID_CHANGE_COL.trim() != '''' && P_SITE_ID_CHANGE_COL.length != 0 && P_SITE_ID_CHANGE_COL.toLowerCase() != ''none'' && P_SITE_ID_CHANGE_COL.toLowerCase() != ''null'' && P_SITE_ID_CHANGE_COL.toLowerCase() != null)
      { v_str = P_SITE_ID_CHANGE_COL;
        var res = v_str.split(",");
        for (var i = 0; i < res.length; i++)
        {
          v_id_chg_indv = res[i] ;
          v_sql = "insert into " + v_stg_schema + "." + v_stg_idc_tbl1 + " (" + v_col_list + ") select SRC.* from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " SRC JOIN ( select distinct new_id  from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " WHERE  UPPER(ID_TYPE) = ''''I'''' ) IDC on ( SRC." + v_id_chg_indv + " = IDC.new_id  );" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();

          v_sql = "delete from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + "  WHERE EXISTS (SELECT 1 FROM ( select distinct new_id  from " + P_SCHEMA_NAME + "." + P_ID_CHANGE_TABLE + " WHERE UPPER(ID_TYPE) = ''''I'''') IDC WHERE ( " + P_TABLE_NAME + "." + v_id_chg_indv + " = IDC.new_id ));" ;
          v_seq_id =v_seq_id + 1 ;
          v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                  "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
          var stmt = snowflake.createStatement( {sqlText: v_sql} );
          var resultSet = stmt.execute();
        }
      }
      //#################################################################################################################
      // END OF ID CHANGE PROCESS
      //#################################################################################################################
      // PULL RECORDS FROM BASE TABLE FOR APPLYING BESTING
      v_sql = "insert into " + v_stg_schema + "." + v_stg_dedupe_tbl_b1 + " (" + v_col_list + ") select * FROM " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " TGT WHERE EXISTS ( SELECT 1 FROM " + v_stg_schema + "." + v_stg_insert_tbl + "  WHERE " + v_nat_updtstr + ");" ;
      v_seq_id =v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();

        //#################################################################################################################
        // APPLYING BESTING LOGIC
        //#################################################################################################################
     // USE STG RECORD IF NK AND ORDER BY COLS ARE SAME //KKA 05/07/2021
      v_sql = "insert into " + v_stg_schema + "." + v_stg_dedupe_tbl_b + " (" + v_col_list + ") select " + v_col_list + " FROM ( SELECT * , ROW_NUMBER() OVER( PARTITION BY " + P_PARTITION_BY_COLS + " ORDER BY " + V_ORDER_BY_COLS + ",dbabestinglogic" + " ) rn_dba_col FROM (select *" + ",1 dbabestinglogic" + " from " + v_stg_schema + "." + v_stg_insert_tbl + " union all select *" + ",2 dbabestinglogic" + " from " + v_stg_schema + "." + v_stg_dedupe_tbl_b1 + " union all select *" + ",3 dbabestinglogic" + " from " + v_stg_schema + "." + v_stg_idc_tbl1 + ") bb ) AA WHERE AA.rn_dba_col = 1;" ;

      v_seq_id =v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();

      v_sql = "select count(*) FROM " + P_SCHEMA_NAME + "." + P_TABLE_NAME ;
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();
      resultSet.next();
      var v_btcnt2 = resultSet.getColumnValue(1);

      v_sql = "select count(*) from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " tgt WHERE EXISTS (SELECT 1 FROM " + v_stg_schema + "." + v_stg_insert_tbl + " WHERE " + v_nat_updtstr + " )";
     //var v_sql111 = "select count(*) from " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " tgt WHERE EXISTS (SELECT 1 FROM " + P_SCHEMA_NAME + "." + v_stg_insert_tbl + " WHERE " + v_nat_updtstr + " )";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();
      resultSet.next();
      var v_stgcnt2 = resultSet.getColumnValue(1);

      if (v_btcnt2 == 0)
        v_pct = 100 ;
      else
        //v_pct = (v_stgcnt2 * 100) / v_btcnt2 ;
	    v_pct == 100;

//      if (v_pct <= v_rebuild_threshold)
//      {
        v_sql = "DELETE FROM " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " WHERE EXISTS (SELECT 1 FROM " + v_stg_schema + "." + v_stg_insert_tbl + " TGT WHERE " + v_nat_delstr + ");" ;
        v_seq_id =v_seq_id + 1 ;
        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
        var stmt = snowflake.createStatement( {sqlText: v_sql} );
        var resultSet = stmt.execute();
//      }
//      if (v_pct > v_rebuild_threshold)
//      {
//        v_sql = "drop table IF EXISTS " + v_stg_schema + "." + P_TABLE_NAME + "__new" ;
//        v_seq_id =v_seq_id + 1 ;
//        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
//                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
//        var stmt = snowflake.createStatement( {sqlText: v_sql} );
//        var resultSet = stmt.execute();
//
//        v_sql = "create table  " + v_stg_schema + "." + P_TABLE_NAME + "__new as select * from (SELECT * FROM " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " tgt WHERE not exists (select 1 from " + v_stg_schema + "." + v_stg_insert_tbl + "  where " + v_nat_updtstr + "))a ; " ;
//        v_seq_id =v_seq_id + 1 ;
//        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
//                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
//        var stmt = snowflake.createStatement( {sqlText: v_sql} );
//        var resultSet = stmt.execute();
//
//        v_sql = "drop table IF EXISTS " + v_stg_schema + "." + P_TABLE_NAME + "__drop" ;
//        v_seq_id =v_seq_id + 1 ;
//        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
//                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
//        var stmt = snowflake.createStatement( {sqlText: v_sql} );
//        var resultSet = stmt.execute();
//
//        v_sql = "ALTER TABLE " + v_stg_schema + "." + P_TABLE_NAME + " RENAME TO  " + v_stg_schema + "." + P_TABLE_NAME + "__drop" + ";"  ;
//        v_seq_id =v_seq_id + 1 ;
//        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
//                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
//        var stmt = snowflake.createStatement( {sqlText: v_sql} );
//        var resultSet = stmt.execute();
//
//        v_sql = "ALTER TABLE " + v_stg_schema + "." + P_TABLE_NAME + "__new RENAME TO " + v_stg_schema + "." + P_TABLE_NAME  + ";"  ;
//        v_seq_id =v_seq_id + 1 ;
//        v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
//                "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
//        var stmt = snowflake.createStatement( {sqlText: v_sql} );
//        var resultSet = stmt.execute();
//      }
      v_sql = "insert into " + P_SCHEMA_NAME + "." + P_TABLE_NAME + " (" + v_col_list + ") select * from " + v_stg_schema + "." + v_stg_dedupe_tbl_b + ";" ;
      v_seq_id =v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();

    }
    if (P_DROP_STG_TABLES.toLowerCase() == ''y'')
    {
      //#################################################################################################################
      // DROP TEMP TABLES
      v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_dedupe_tbl + ";";
      v_seq_id = v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();

      v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_dedupe_tbl_b + ";";
      v_seq_id = v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();

      v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_dedupe_tbl_b1 + ";";
      v_seq_id = v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();

      v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_gen_skey + ";";
      v_seq_id = v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();

      v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_idc_tbl1 + ";";
      v_seq_id = v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();

      v_sql = "drop table if exists " + v_stg_schema + "." + v_tmp_stg_dedupe_tbl_sk + ";";
      v_seq_id = v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();

      v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_insert_tbl_new + ";";
      v_seq_id = v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();
	  
	  v_sql = "drop table IF EXISTS " + P_SCHEMA_NAME + "." + P_TABLE_NAME + "__drop" ;
      v_seq_id = v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();

      v_sql = "drop table if exists " + v_stg_schema + "." + v_stg_insert_tbl + ";";
      v_seq_id = v_seq_id + 1 ;
      v_sql = "insert into " + v_stg_schema + ".dba_partitioning_log_table (pid,client_project_id,filename,process_id,seq_id,part_sql,base_table,done,insert_date) " +
              "select ''" + P_PID + "'',''" + P_CLIENT_PROJECT_ID + "'',''" + P_FILENAME +"'', " + v_process_id + "," + v_seq_id +",''" + v_sql + "'',''"+ P_TABLE_NAME + "'',''n'',to_timestamp(current_timestamp) ;";
      var stmt = snowflake.createStatement( {sqlText: v_sql} );
      var resultSet = stmt.execute();
    }
  }
}

  v_sql = "SELECT seq_id,part_sql, process_id from " + v_stg_schema + ".dba_partitioning_log_table where upper(done) = ''N'' and upper(base_table) = ''"+ P_TABLE_NAME.toUpperCase() + "'' and " +
          " process_id  in (select max(process_id) from " + v_stg_schema + ".dba_partitioning_log_table where upper(base_table) = ''"+ P_TABLE_NAME.toUpperCase() + "'') order by process_id, seq_id";
  var stmt = snowflake.createStatement( {sqlText: v_sql} );
  var resultSet = stmt.execute();
  while (resultSet.next())
  {
    var v_seq_id = resultSet.getColumnValue(1);
    var v_sql_full = resultSet.getColumnValue(2);
    var newtmp = v_sql_full.replace(/"/g,String.fromCharCode(39));
    var v_process_id = resultSet.getColumnValue(3);
    var stmt1 = snowflake.createStatement( {sqlText: newtmp} );
    var resultSet1 = stmt1.execute();
    var v_rows_affected = stmt1.getRowCount()
    v_sql = "update " + v_stg_schema + ".dba_partitioning_log_table set done = ''y'', update_date = to_timestamp(current_timestamp),  rows_affected = " + v_rows_affected +
              " where process_id = ''" + v_process_id + "'' and seq_id = " + v_seq_id+ " and upper(base_table) = ''"+ P_TABLE_NAME.toUpperCase() + "'';" ;

    var stmt1 = snowflake.createStatement( {sqlText: v_sql} );
    var resultSet1 = stmt1.execute();
  }

return 0;
';
