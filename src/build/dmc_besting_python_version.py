#!/usr/bin/env python

########################################################################
# created by: Database Management competency
# created on: 2017-03-21
# description: It will perform IDC and besting
# script: dmc_besting.py
########################################################################
from sys import exit
from sqlalchemy import text
import pandas as pd
import getLoadConfig


successCode = 0
errorCode = 1
InvalidArgsCode = 2
failedStr = 'FAILED'
completedStr = 'COMPLETED'

tmp_stg_gen_skey = '___sp__daily_gen_skey_tbl'
tmp_stg_insert_tbl = '___sp__daily_insert_tbl'
tmp_stg_idc_tbl1 = '___sp__daily_idc1_tbl'
tmp_stg_merge_tbl = '___sp__daily_merge_tbl'
tmp_stg_dedupe_tbl = '___sp__daily_dedupe_tbl'
tmp_stg_dedupe_tbl_b = '___sp__daily_dedupe_tbl_b'
tmp_stg_dedupe_tbl_b1 = '___sp__daily_dedupe_tbl_b1'
tmp_stg_dedupe_tbl_sk1 = '___sp__daily_dedupe_tbl_sk'
tmp_tbname_drop = '__drop'

global dbEngine
dbEngine = getLoadConfig.LoadEngine

def is_empty(string):
    if string is None:
        return True
    elif string.strip() == '' or string.strip().lower() == 'none' or string.strip().lower() == 'n/a' or string.strip().lower() == 'na':
        return True
    else:
        return False

def create_table_as_select(schema_name, table_name, select_sql):
    try:
        _dbEngine  = getLoadConfig.LoadEngine
        sql = 'CREATE TABLE ' + schema_name + '.' + table_name + ' AS ' + select_sql
        connection = _dbEngine.connect()
        try:
            connection.execute(sql)
        finally:
            connection.close()
            _dbEngine.dispose()
    except Exception as e:
        errorStr = '|| >> ERROR << (create_table_as_select): ' + str(e)
        print(errorStr)
        raise


def drop_table(schema_name, table_name):
    try:
        sql = 'DROP TABLE IF EXISTS ' + schema_name + '.' + table_name + ';'
        dbEngine.execute(sql)
    except Exception as e:
        errorStr = '|| >> ERROR << (drop_table): ' + str(e)
        print(errorStr)
        raise


def dba_partition_log_insert(MetaEngine, part_sql, base_table):
    try:

        if MetaEngine is None:
            print('|| >> ERROR << MetaEngine argument is required')
            exit(InvalidArgsCode)
        if part_sql is None:
            print('|| >> ERROR << part_sql argument is required')
            exit(InvalidArgsCode)

        sqlQuery = """
            insert into dba_partitioning_log_table(Part_SQL,Base_Table) values (:part_sql,:base_table)
        """
        sqlQuery = text(sqlQuery)

        MetaEngine.execute(sqlQuery, part_sql=part_sql, base_table=base_table)

    except Exception as e:
        errorStr = '|| >> ERROR << (dba_partition_log_insert): ' + str(e)
        print(errorStr)
        raise


def dba_partition_log_update(MetaEngine, id, base_table):
    try:

        if MetaEngine is None:
            print('|| >> ERROR << MetaEngine argument is required')
            exit(InvalidArgsCode)
        if id is None:
            print('|| >> ERROR << id argument is required')
            exit(InvalidArgsCode)

        sqlQuery = """
            update dba_partitioning_log_table set done='Y' where id=:id and base_table=:base_table
        """
        sqlQuery = text(sqlQuery)

        MetaEngine.execute(sqlQuery, id=id, base_table=base_table)

    except Exception as e:
        errorStr = '|| >> ERROR << (dba_partition_log_update): ' + str(e)
        print(errorStr)
        raise


def run_create_table(schema_name, table_name):
    try:

        if schema_name is None:
            print('|| >> ERROR << schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('|| >> ERROR << table_name argument is required')
            exit(InvalidArgsCode)

        stg_dedupe_tbl_b = ''.join((table_name, tmp_stg_dedupe_tbl_b))
        stg_dedupe_tbl_b1 = ''.join((table_name, tmp_stg_dedupe_tbl_b1))
        stg_gen_skey = ''.join((table_name, tmp_stg_gen_skey))
        tmp_stg_dedupe_tbl_sk = ''.join((table_name, tmp_stg_dedupe_tbl_sk1))
        stg_idc_tbl1 = ''.join((table_name, tmp_stg_idc_tbl1))

        s = 'select * from %s.%s limit 0;' % (schema_name, table_name)
        create_table_as_select(schema_name, stg_dedupe_tbl_b, s)

        s = 'select * from %s.%s limit 0;' % (schema_name, table_name)
        create_table_as_select(schema_name, stg_dedupe_tbl_b1, s)

        s = 'select * from %s.%s limit 0;' % (schema_name, table_name)
        create_table_as_select(schema_name, stg_idc_tbl1, s)

        s = 'select * from %s.%s limit 0;' % (schema_name, table_name)
        create_table_as_select(schema_name, tmp_stg_dedupe_tbl_sk, s)

        s = 'select *,cast(null as BIGINT) as rn_dba from %s.%s limit 0;' % (schema_name, table_name)
        create_table_as_select(schema_name, stg_gen_skey, s)

    except Exception as e:
        errorStr = '|| >> ERROR << (run_create_table): ' + str(e)
        print(errorStr)
        raise


def get_col_names(schema_name, table_name):
    try:

        if schema_name is None:
            print('|| >> ERROR << schema_name argument is required')
        if table_name is None:
            print('|| >> ERROR << table_name argument is required')

        str = ""
        sql = """select column_name from  information_schema.columns
        where upper(table_schema) = '""" + schema_name.upper() + """'
        and upper(table_name) = '""" + table_name.upper() + """'
        ORDER BY ordinal_position asc"""

        _ = pd.read_sql(sql, dbEngine)
        str2 = ','.join(x for x in _.column_name)

        return str2

    except Exception as e:
        errorStr = '|| >> ERROR << (get_col_names): ' + str(e)
        print(errorStr)
        raise



def dmc_clear_log(MetaEngine, table_name):
    try:

        if MetaEngine is None:
            print('|| >> ERROR << MetaEngine argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('|| >> ERROR << table_name argument is required')
            exit(InvalidArgsCode)

        sqlQuery = """
            select * from dba_partitioning_log_table where base_table=:table_name and done='N';
        """
        sqlQuery = text(sqlQuery)
        row = pd.read_sql(sqlQuery, MetaEngine, params={'table_name': table_name})

        if row.shape[0] != 0:
            print("|| >> ################################################################################################")
            print("|| >> Found unprocessed records in meta table. This process will delete these and restart. ")
            print("|| >> ################################################################################################")

        sqlQuery = """
            delete from dba_partitioning_log_table where base_table=:table_name and done='N';
        """

        sqlQuery = text(sqlQuery)

        MetaEngine.execute(sqlQuery, table_name=table_name)

        return '0'

    except Exception as e:
        errorStr = '|| >> ERROR << (dmc_clear_log): ' + str(e)
        print(errorStr)
        raise


def run_dedupe_stage_table(MetaEngine, schema_name, table_name, partition_by_cols, order_by_cols):
    try:
        if MetaEngine is None:
            print('|| >> ERROR << MetaEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('|| >> ERROR << schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('|| >> ERROR << table_name argument is required')
            exit(InvalidArgsCode)
        if partition_by_cols is None:
            print('|| >> ERROR << partition_by_cols argument is required')
            exit(InvalidArgsCode)
        if order_by_cols is None:
            print('|| >> ERROR << order_by_cols argument is required')
            exit(InvalidArgsCode)

        tmp_stg_dedupe_tbl_sk = ''.join((table_name, tmp_stg_dedupe_tbl_sk1))
        stg_insert_tbl = ''.join((table_name, tmp_stg_insert_tbl))
        col_name = get_col_names(schema_name, table_name)

        sqlstmt = '''insert into %s.%s (%s) select %s FROM ( SELECT * , ROW_NUMBER() OVER( PARTITION BY %s ORDER BY %s) rn_dba_col FROM  %s.%s ) AA  WHERE AA.rn_dba_col = 1 ;delete from %s.%s where true;insert into %s.%s (%s) select %s from %s.%s;''' % (
            schema_name, tmp_stg_dedupe_tbl_sk, col_name, col_name, partition_by_cols, order_by_cols, schema_name,
            stg_insert_tbl, schema_name, stg_insert_tbl, schema_name, stg_insert_tbl, col_name, col_name,
            schema_name, tmp_stg_dedupe_tbl_sk)

        dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

    except Exception as e:
        errorStr = '|| >> ERROR << (run_dedupe_stage_table): ' + str(e)
        print(errorStr)
        raise


def retain_processid(MetaEngine, schema_name, table_name, retain_col_list, natural_key):
    try:

        if MetaEngine is None:
            print('|| >> ERROR << MetaEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('|| >> ERROR << schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('|| >> ERROR << table_name argument is required')
            exit(InvalidArgsCode)
        if retain_col_list is None:
            print('|| >> ERROR << retain_col_list argument is required')
            exit(InvalidArgsCode)
        if natural_key is None:
            print('|| >> ERROR << natural_key argument is required')
            exit(InvalidArgsCode)

        stg_insert_tbl = ''.join((table_name, tmp_stg_insert_tbl))
        keysnew = natural_key.split(',')
        retainnew = retain_col_list.split(',')

        if len(keysnew) == 1 and len(retainnew) == 1:
            sqlstmt = '''UPDATE %s.%s SET %s=b.%s from %s.%s b where  %s.%s=b.%s;''' % (
                schema_name, stg_insert_tbl, retain_col_list, retain_col_list, schema_name,
                table_name, stg_insert_tbl, natural_key, natural_key)

            dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

        if len(keysnew) == 1 and len(retainnew) > 1:
            s = ["UPDATE %s.%s SET " % (schema_name, stg_insert_tbl)]
            for j in retainnew:
                s.append(' %s.%s=b.%s,' % (stg_insert_tbl, j, j))

            str1 = ''.join(s)
            sqlstmt = str1[:-1] + ' from %s.%s b where %s.%s=b.%s;' % (
                schema_name, table_name, stg_insert_tbl, natural_key, natural_key)

            dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

        if len(keysnew) > 1 and len(retainnew) == 1:
            fkey = (keysnew[0])
            skey = (keysnew[1:])
            s = ["UPDATE %s.%s SET %s=b.%s from %s.%s b where %s.%s=b.%s" % (
                schema_name, stg_insert_tbl, retain_col_list, retain_col_list, schema_name,
                table_name, stg_insert_tbl, fkey, fkey)]
            for i in skey:
                s.append(' and %s.%s=b.%s' % (stg_insert_tbl, i, i))
            str1 = ''.join(s)
            str2 = ''
            sqlstmt = " ".join((str1, str2))

            dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

        if len(keysnew) > 1 and len(retainnew) > 1:
            s = ["UPDATE %s.%s SET " % (schema_name, stg_insert_tbl)]
            for j in retainnew:
                s.append(' %s.%s=b.%s,' % (stg_insert_tbl, j, j))

            fkey = (keysnew[0])
            skey = (keysnew[1:])

            str1 = ''.join(s)
            s = [str1[:-1] + " from %s.%s b where %s.%s=b.%s" % (
                schema_name, table_name, stg_insert_tbl, fkey, fkey)]

            for i in skey:
                s.append(' and %s.%s=b.%s' % (stg_insert_tbl, i, i))
            str1 = ''.join(s)
            str2 = ''
            sqlstmt = " ".join((str1, str2))

            dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

    except Exception as e:
        errorStr = '|| >> ERROR << (retain_processid): ' + str(e)
        print(errorStr)
        raise


def run_gen_skey(MetaEngine, schema_name, table_name, natural_key, surrogate_key):
    try:

        if MetaEngine is None:
            print('|| >> ERROR << MetaEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('|| >> ERROR << schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('|| >> ERROR << table_name argument is required')
            exit(InvalidArgsCode)
        if natural_key is None:
            print('|| >> ERROR << natural_key argument is required')
            exit(InvalidArgsCode)
        if surrogate_key is None:
            print('|| >> ERROR << surrogate_key argument is required')
            exit(InvalidArgsCode)

        col_name = get_col_names(schema_name, table_name)
        stg_gen_skey = ''.join((table_name, tmp_stg_gen_skey))
        stg_insert_tbl = ''.join((table_name, tmp_stg_insert_tbl))
        keysnew = natural_key.split(',')

        if len(keysnew) == 1:
            sqlstmt = '''UPDATE %s.%s SET %s=b.%s from %s.%s b where  %s.%s=b.%s;''' % (
                schema_name, stg_insert_tbl, surrogate_key, surrogate_key, schema_name, table_name,
                stg_insert_tbl, natural_key, natural_key)

        if len(keysnew) > 1:
            keysnew = natural_key.split(',')
            fkey = (keysnew[0])
            skey = keysnew[1:]
            s = ["UPDATE %s.%s SET %s=b.%s from %s.%s b where %s.%s=b.%s" % (
                schema_name, stg_insert_tbl, surrogate_key, surrogate_key, schema_name, table_name,
                stg_insert_tbl, fkey, fkey)]
            for i in skey:
                s.append(' and (%s.%s=b.%s)' % (stg_insert_tbl, i, i))
            str1 = ''.join(s)
            str2 = ''
            sqlstmt = " ".join((str1, str2))

        dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

        sqlstmt = '''insert into %s.%s (%s,rn_dba) select * from (SELECT  *,ROW_NUMBER() OVER(ORDER BY (select 1)) rn_dba FROM %s.%s where (%s is null or %s=0)) t;''' % (
            schema_name, stg_gen_skey, col_name, schema_name, stg_insert_tbl, surrogate_key, surrogate_key)

        dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

        if len(keysnew) == 1:
            sqlstmt = '''UPDATE %s.%s SET %s=b.rn_dba+(select coalesce(max(%s),0) from %s.%s) from %s.%s b where %s.%s=b.%s;''' % (
                schema_name, stg_insert_tbl, surrogate_key, surrogate_key, schema_name, table_name,
                schema_name, stg_gen_skey, stg_insert_tbl, natural_key, natural_key)
        if len(keysnew) > 1:
            keysnew = natural_key.split(',')
            fkey = (keysnew[0])
            skey = keysnew[1:]
            s = [
                "UPDATE %s.%s  SET %s=b.rn_dba+(select coalesce(max(%s),0) from %s.%s) from %s.%s b where %s.%s=b.%s" % (
                    schema_name, stg_insert_tbl, surrogate_key, surrogate_key, schema_name,
                    table_name,
                    schema_name, stg_gen_skey, stg_insert_tbl, fkey, fkey)]
            for i in skey:
                s.append(' and (%s.%s=b.%s)' % (stg_insert_tbl, i, i))
            str1 = ''.join(s)
            str2 = ''
            sqlstmt = " ".join((str1, str2))

        dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

    except Exception as e:
        errorStr = '|| >> ERROR << (run_gen_skey): ' + str(e)
        print(errorStr)
        raise


def run_idc(MetaEngine, schema_name, table_name, id_change_table, indiv_id_change_col=None, add_id_change_col=None, house_id_change_col=None):
    try:

        if MetaEngine is None:
            print('|| >> ERROR << MetaEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('|| >> ERROR << schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('|| >> ERROR << table_name argument is required')
            exit(InvalidArgsCode)

        col_name = get_col_names(schema_name, table_name)
        stg_idc_tbl1 = ''.join((table_name, tmp_stg_idc_tbl1))

        if not is_empty(indiv_id_change_col):
            sqlstmt = '''insert into %s.%s (%s) select SRC.* from %s.%s SRC JOIN %s.%s IDC on ( SRC.%s = IDC.old_id );update %s.%s set %s=idc.new_id from %s.%s idc where %s.%s=idc.old_id ;delete from %s.%s WHERE EXISTS (SELECT 1 FROM %s.%s IDC WHERE ( %s.%s = IDC.old_id ));''' % (
                schema_name, stg_idc_tbl1, col_name, schema_name, table_name, schema_name, id_change_table,
                indiv_id_change_col, schema_name, stg_idc_tbl1, indiv_id_change_col, schema_name,
                id_change_table, stg_idc_tbl1, indiv_id_change_col, schema_name, table_name, schema_name,
                id_change_table, table_name, indiv_id_change_col)

            dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

        if not is_empty(add_id_change_col):
            sqlstmt = '''insert into %s.%s (%s) select SRC.* from %s.%s SRC JOIN %s.%s IDC on ( SRC.%s = IDC.old_id );update %s.%s set %s=idc.new_id from %s.%s idc where %s.%s=idc.old_id ;delete from %s.%s WHERE EXISTS (SELECT 1 FROM %s.%s IDC WHERE ( %s.%s = IDC.old_id ));''' % (
                schema_name, stg_idc_tbl1, col_name, schema_name, table_name, schema_name, id_change_table,
                add_id_change_col, schema_name, stg_idc_tbl1, add_id_change_col, schema_name,
                id_change_table,
                stg_idc_tbl1, add_id_change_col, schema_name, table_name, schema_name, id_change_table,
                table_name, add_id_change_col)

            dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

        if not is_empty(house_id_change_col):
            sqlstmt = '''insert into %s.%s (%s) select SRC.* from %s.%s SRC JOIN %s.%s IDC on ( SRC.%s = IDC.old_id );update %s.%s set %s=idc.new_id from %s.%s idc where %s.%s=idc.old_id ;delete from %s.%s WHERE EXISTS (SELECT 1 FROM %s.%s IDC WHERE ( %s.%s = IDC.old_id ));''' % (
                schema_name, stg_idc_tbl1, col_name, schema_name, table_name, schema_name, id_change_table,
                house_id_change_col, schema_name, stg_idc_tbl1, house_id_change_col, schema_name,
                id_change_table, stg_idc_tbl1, house_id_change_col, schema_name, table_name, schema_name,
                id_change_table, table_name, house_id_change_col)

            dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

    except Exception as e:
        errorStr = '|| >> ERROR << (run_idc): ' + str(e)
        print(errorStr)
        raise


def run_dedupe_stg(MetaEngine, schema_name, table_name, partition_by_cols, order_by_cols, source_data_2_best, truncate,
                   replace_existing, natural_key, id_change_table, indiv_id_change_col, add_id_change_col,
                   house_id_change_col,rebuild_threshold):
    try:

        if MetaEngine is None:
            print('|| >> ERROR << MetaEngine argument is required')
            exit(InvalidArgsCode)
        if schema_name is None:
            print('|| >> ERROR << schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('|| >> ERROR << table_name argument is required')
            exit(InvalidArgsCode)
        if partition_by_cols is None:
            print('|| >> ERROR << partition_by_cols argument is required')
            exit(InvalidArgsCode)
        if order_by_cols is None:
            print('|| >> ERROR << order_by_cols argument is required')
            exit(InvalidArgsCode)
        if source_data_2_best is None:
            print('|| >> ERROR << source_data_2_best argument is required')
            exit(InvalidArgsCode)
        if truncate is None:
            print('|| >> ERROR << truncate argument is required')
            exit(InvalidArgsCode)
        if replace_existing is None:
            print('|| >> ERROR << replace_existing argument is required')
            exit(InvalidArgsCode)
        if natural_key is None:
            print('|| >> ERROR << natural_key argument is required')
            exit(InvalidArgsCode)


        col_name = get_col_names(schema_name, table_name)
        stg_insert_tbl = ''.join((table_name, tmp_stg_insert_tbl))
        stg_dedupe_tbl = ''.join((table_name, tmp_stg_dedupe_tbl))
        stg_idc_tbl1 = ''.join((table_name, tmp_stg_idc_tbl1))
        stg_dedupe_tbl_b1 = ''.join((table_name, tmp_stg_dedupe_tbl_b1))
        stg_dedupe_tbl_b = ''.join((table_name, tmp_stg_dedupe_tbl_b))

        if source_data_2_best == "N":
            if truncate == "Y":
                sqlstmt = '''delete from %s.%s where true;''' % (schema_name, table_name)
                dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

            if replace_existing == "N":
                sqlstmt = '''insert into %s.%s  select %s FROM ( SELECT * , ROW_NUMBER() OVER( PARTITION BY %s ORDER BY %s) rn_dba_col FROM ( select * from %s.%s union all select * from %s.%s) bb) AA  WHERE AA.rn_dba_col = 1 ;insert into %s (%s)select (%s) from %s;''' % (
                    schema_name, stg_dedupe_tbl, col_name, partition_by_cols, order_by_cols, schema_name,
                    stg_insert_tbl, schema_name, stg_idc_tbl1, table_name, col_name, col_name, stg_dedupe_tbl)
                dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

            if replace_existing == "Y":
                sqlstmt = '''drop table if exists %s;create table %s as select * FROM ( SELECT * , ROW_NUMBER() OVER( PARTITION BY %s ORDER BY %s) rn_dba_col FROM ( select * from %s.%s union all select * from %s.%s) bb) AA  WHERE AA.rn_dba_col = 1 ;alter table %s drop column rn_dba_col;''' % (
                    stg_dedupe_tbl, stg_dedupe_tbl, partition_by_cols, order_by_cols, schema_name, stg_insert_tbl,
                    schema_name, stg_idc_tbl1, stg_dedupe_tbl)
                dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

                sqlstmt = '''select count(*) from %s.%s;''' %(schema_name,table_name)
                btcnt = dbEngine.execute(sqlstmt)
                btcnt1= btcnt.fetchone()
                btcnt2= btcnt1[0]


                sqlstmt = '''select count(*) FROM %s.%s %s WHERE EXISTS (SELECT 1 FROM %s.%s WHERE %s.%s = %s.%s);''' % (schema_name, table_name, table_name, schema_name, stg_insert_tbl, table_name, natural_key,stg_insert_tbl, natural_key)
                stgcnt = dbEngine.execute(sqlstmt)
                stgcnt1 = stgcnt.fetchone()
                stgcnt2 = stgcnt1[0]
                pct =  (stgcnt2 * 100) /btcnt2

                if (len(natural_key) == 1 and pct < rebuild_threshold):
                    sqlstmt = '''DELETE FROM %s.%s WHERE EXISTS (SELECT 1 FROM %s.%s STG WHERE %s.%s = %s.%s);''' % (
                        schema_name, table_name,  schema_name, stg_insert_tbl, table_name, natural_key,
                        stg_insert_tbl, natural_key)
                    dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

                if (len(natural_key) == 1 and pct > rebuild_threshold):
                    sqlstmt = '''create or replace table %s.%s__new like %s.%s;insert into %s.%s__new select * from (SELECT * FROM %s.%s WHERE not exists (select 1 from %s.%s %s where (%s.%s=%s.%s)));drop table if exists %s.%s__drop;alter table %s.%s rename to %s__drop;alter table %s.%s__new rename to %s;''' % (
                        schema_name, table_name,schema_name, table_name,schema_name, table_name,  schema_name,table_name,schema_name, stg_insert_tbl,  stg_insert_tbl ,table_name, natural_key,
                        stg_insert_tbl, natural_key,schema_name,table_name,schema_name,table_name,table_name,schema_name,table_name,table_name)
                    dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

                if len(natural_key) > 1 and pct < rebuild_threshold:
                    keysnew = natural_key.split(',')
                    fkey = (keysnew[0])
                    skey = keysnew[1:]
                    s = ["DELETE FROM %s.%s WHERE EXISTS (SELECT 1 FROM %s.%s %s WHERE (%s.%s = %s.%s)" % (
                        schema_name, table_name, schema_name, stg_insert_tbl, stg_insert_tbl, table_name,
                        fkey, stg_insert_tbl, fkey)]
                    for i in skey:
                        s.append(' and (%s.%s=%s.%s)' % (table_name, i, stg_insert_tbl, i))
                    str1 = ''.join(s)
                    str2 = ')'
                    sqlstmt = " ".join((str1, str2))
                    dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

                    sqlstmt = '''drop table if exists %s.%s__drop;alter table %s.%s rename to %s__drop;alter table %s.%s__new rename to %s;''' % (schema_name,table_name,schema_name,table_name,table_name,schema_name,table_name,table_name)
                    dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

                if len(natural_key) > 1 and pct > rebuild_threshold:
                    keysnew = natural_key.split(',')
                    fkey = (keysnew[0])
                    skey = keysnew[1:]
                    s = ["create or replace table %s.%s__new like %s.%s;insert into %s.%s__new select * from (select * FROM %s.%s WHERE not EXISTS (SELECT 1 FROM %s.%s %s WHERE (%s.%s = %s.%s)" % (
                        schema_name, table_name,schema_name, table_name,schema_name, table_name,schema_name, table_name, schema_name, stg_insert_tbl, stg_insert_tbl, table_name,
                        fkey, stg_insert_tbl, fkey)]
                    for i in skey:
                        s.append(' and (%s.%s=%s.%s)' % (table_name, i, stg_insert_tbl, i))
                    str1 = ''.join(s)
                    str2 = ') );'
                    sqlstmt = " ".join((str1, str2))
                    dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

                    sqlstmt = '''drop table if exists %s.%s__drop;alter table %s.%s rename to %s__drop;alter table %s.%s__new rename to %s;''' % (schema_name,table_name,schema_name,table_name,table_name,schema_name,table_name,table_name)
                    dba_partition_log_insert(MetaEngine, sqlstmt, table_name)


                sqlstmt = '''insert into %s.%s select * from %s;''' % (schema_name,table_name, stg_dedupe_tbl)
                dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

        if source_data_2_best == "Y":

            if not is_empty(indiv_id_change_col):
                sqlstmt = '''insert into %s.%s (%s) select SRC.* from %s.%s SRC JOIN ( select distinct new_id  from %s.%s ) IDC on ( SRC.%s = IDC.new_id );delete  from %s.%s WHERE EXISTS (SELECT 1 FROM ( select distinct new_id  from %s.%s ) IDC WHERE ( %s.%s = IDC.new_id ));''' % (
                    schema_name, stg_idc_tbl1, col_name, schema_name, table_name, schema_name, id_change_table,
                    indiv_id_change_col, schema_name, table_name, schema_name, id_change_table,
                    table_name, indiv_id_change_col)
                dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

            if not is_empty(house_id_change_col):
                sqlstmt = '''insert into %s.%s (%s) select SRC.* from %s.%s SRC JOIN ( select distinct new_id  from %s.%s ) IDC on ( SRC.%s = IDC.new_id );delete  from %s.%s WHERE EXISTS (SELECT 1 FROM ( select distinct new_id  from %s.%s ) IDC WHERE ( %s.%s = IDC.new_id ));''' % (
                    schema_name, stg_idc_tbl1, col_name, schema_name, table_name, schema_name, id_change_table,
                    house_id_change_col, schema_name, table_name, schema_name, id_change_table,
                    table_name, house_id_change_col)
                dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

            if not is_empty(add_id_change_col):
                sqlstmt = '''insert into %s.%s (%s) select SRC.* from %s.%s SRC JOIN ( select distinct new_id  from %s.%s ) IDC on ( SRC.%s = IDC.new_id );delete  from %s.%s WHERE EXISTS (SELECT 1 FROM ( select distinct new_id  from %s.%s ) IDC WHERE ( %s.%s = IDC.new_id ));''' % (
                    schema_name, stg_idc_tbl1, col_name, schema_name, table_name, schema_name, id_change_table,
                    add_id_change_col, schema_name, table_name, schema_name, id_change_table, table_name,
                    add_id_change_col)
                dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

            keysnew = natural_key.split(',')
            fkey = (keysnew[0])
            skey = keysnew[1:]

            if len(keysnew) == 1:
                sqlstmt = '''insert into %s.%s (%s) select * FROM %s.%s AA WHERE EXISTS ( SELECT 1 FROM %s.%s STG WHERE AA.%s = STG.%s);''' % (
                    schema_name, stg_dedupe_tbl_b1, col_name, schema_name, table_name, schema_name, stg_insert_tbl,
                    natural_key, natural_key)

                dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

            if len(keysnew) > 1:
                s = [
                    "insert into %s.%s (%s) select * FROM %s.%s %s WHERE EXISTS ( SELECT 1 FROM %s.%s %s  WHERE (%s.%s = %s.%s) " % (
                        schema_name, stg_dedupe_tbl_b1, col_name, schema_name, table_name, table_name, schema_name,
                        stg_insert_tbl, stg_insert_tbl, table_name, fkey, stg_insert_tbl, fkey)]
                for i in skey:
                    s.append(' and (%s.%s=%s.%s)' % (table_name, i, stg_insert_tbl, i))
                str1 = ''.join(s)
                str2 = ')'
                sqlstmt = " ".join((str1, str2))
                dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

            sqlstmt = '''insert into %s.%s (%s) select %s FROM ( SELECT * , ROW_NUMBER() OVER( PARTITION BY %s ORDER BY %s) rn_dba_col FROM (select * from %s.%s union all select * from %s.%s union all select * from %s.%s) bb ) AA WHERE AA.rn_dba_col = 1;''' % (
                schema_name, stg_dedupe_tbl_b, col_name, col_name, partition_by_cols, order_by_cols, schema_name, stg_insert_tbl,
                schema_name, stg_dedupe_tbl_b1, schema_name, stg_idc_tbl1)
            dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

            sqlstmt = '''select count(*) from %s.%s;''' %(schema_name,table_name)
            btcnt = dbEngine.execute(sqlstmt)
            btcnt1= btcnt.fetchone()
            btcnt2= btcnt1[0]


            sqlstmt = '''select count(*) FROM %s.%s %s WHERE EXISTS (SELECT 1 FROM %s.%s WHERE %s.%s = %s.%s);''' % (schema_name, table_name, table_name, schema_name, stg_insert_tbl, table_name, natural_key,stg_insert_tbl, natural_key)
            stgcnt = dbEngine.execute(sqlstmt)
            stgcnt1 = stgcnt.fetchone()
            stgcnt2 = stgcnt1[0]
            pct =  (stgcnt2 * 100) /btcnt2

            if len(keysnew) == 1 and pct < rebuild_threshold:
                sqlstmt = '''DELETE FROM %s.%s WHERE EXISTS (SELECT 1 FROM %s.%s STG WHERE %s.%s = STG.%s);''' % (
                    schema_name, table_name, schema_name, stg_insert_tbl, table_name, natural_key,
                    natural_key)
                dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

            if (len(keysnew) == 1 and pct > rebuild_threshold):
                sqlstmt = '''create or replace table %s.%s__new like %s.%s;insert into %s.%s__new select * from (SELECT * FROM %s.%s WHERE not exists (select 1 from %s.%s %s where (%s.%s=%s.%s)));
                        drop table if exists %s.%s__drop;alter table %s.%s rename to %s__drop;alter table %s.%s__new rename to %s;''' % (
                        schema_name, table_name, schema_name, table_name,schema_name,table_name,schema_name,table_name,schema_name, stg_insert_tbl,  stg_insert_tbl ,table_name, natural_key,
                        stg_insert_tbl, natural_key,schema_name,table_name,schema_name,table_name,table_name,schema_name,table_name,table_name)
                dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

            if len(keysnew) > 1 and pct < rebuild_threshold: 
                s = ["DELETE FROM %s.%s WHERE EXISTS (SELECT 1 FROM %s.%s %s WHERE (%s.%s = %s.%s)" % (
                    schema_name, table_name, schema_name, stg_insert_tbl, stg_insert_tbl, table_name,
                    fkey, stg_insert_tbl, fkey)]
                for i in skey:
                    s.append(' and (%s.%s=%s.%s)' % (table_name, i, stg_insert_tbl, i))
                str1 = ''.join(s)
                str2 = ')'
                sqlstmt = " ".join((str1, str2))
                dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

            if len(keysnew) > 1 and pct > rebuild_threshold:
                    keysnew = natural_key.split(',')
                    fkey = (keysnew[0])
                    skey = keysnew[1:]
                    s = ["create or replace table %s.%s__new like %s.%s;insert into %s.%s__new select * from (select * FROM %s.%s WHERE not EXISTS (SELECT 1 FROM %s.%s %s WHERE (%s.%s = %s.%s)" % (
                        schema_name, table_name,schema_name, table_name,schema_name, table_name,schema_name, table_name, schema_name, stg_insert_tbl, stg_insert_tbl, table_name,
                        fkey, stg_insert_tbl, fkey)]
                    for i in skey:
                        s.append(' and (%s.%s=%s.%s)' % (table_name, i, stg_insert_tbl, i))
                    str1 = ''.join(s)
                    str2 = '));' 
                    sqlstmt = " ".join((str1, str2))
                    dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

                    sqlstmt = '''drop table if exists %s.%s__drop;alter table %s.%s rename to %s__drop;alter table %s.%s__new rename to %s;''' % (schema_name,table_name,schema_name,table_name,table_name,schema_name,table_name,table_name)
                    dba_partition_log_insert(MetaEngine, sqlstmt, table_name)


            sqlstmt = '''insert into %s.%s (%s) select * from %s.%s;''' % (
                schema_name, table_name, col_name, schema_name, stg_dedupe_tbl_b)
            dba_partition_log_insert(MetaEngine, sqlstmt, table_name)

    except Exception as e:
        errorStr = '|| >> ERROR << (run_dedupe_stg): ' + str(e)
        print(errorStr)
        raise


def drop_stgtbl(schema_name, table_name):
    try:

        if schema_name is None:
            print('|| >> ERROR << schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('|| >> ERROR << table_name argument is required')
            exit(InvalidArgsCode)

        stg_dedupe_tbl_b = ''.join((table_name, tmp_stg_dedupe_tbl_b))
        stg_dedupe_tbl = ''.join((table_name, tmp_stg_dedupe_tbl))
        stg_dedupe_tbl_b1 = ''.join((table_name, tmp_stg_dedupe_tbl_b1))
        stg_gen_skey = ''.join((table_name, tmp_stg_gen_skey))
        tmp_stg_dedupe_tbl_sk = ''.join((table_name, tmp_stg_dedupe_tbl_sk1))
        stg_idc_tbl1 = ''.join((table_name, tmp_stg_idc_tbl1))
        tbname_drop = ''.join((table_name, tmp_tbname_drop))

        drop_table(schema_name, stg_dedupe_tbl_b)
        drop_table(schema_name, stg_dedupe_tbl_b1)
        drop_table(schema_name, stg_idc_tbl1)
        drop_table(schema_name, tmp_stg_dedupe_tbl_sk)
        drop_table(schema_name, stg_gen_skey)
        drop_table(schema_name, tbname_drop)
        drop_table(schema_name, stg_dedupe_tbl_b)
        drop_table(schema_name, stg_dedupe_tbl)


    except Exception as e:
        errorStr = '|| >> ERROR << (drop_stgtbl): ' + str(e)
        print(errorStr)
        raise


def drop_instbl(schema_name, table_name):
    try:

        if schema_name is None:
            print('|| >> ERROR << schema_name argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('|| >> ERROR << table_name argument is required')
            exit(InvalidArgsCode)

        stg_insert_tbl = ''.join((table_name, tmp_stg_insert_tbl))

        drop_table(schema_name, stg_insert_tbl)

    except Exception as e:
        errorStr = '|| >> ERROR << (drop_instbl): ' + str(e)
        print(errorStr)
        raise


def run_final_sql(MetaEngine, table_name):
    try:
        if MetaEngine is None:
            print('|| >> ERROR << MetaEngine argument is required')
            exit(InvalidArgsCode)
        if table_name is None:
            print('|| >> ERROR << table_name argument is required')
            exit(InvalidArgsCode)

        sqlQuery = '''select * from dba_partitioning_log_table where base_table=:table_name and done='N' order by id; '''

        sqlQuery = text(sqlQuery)
        resultSet = pd.read_sql(sqlQuery, MetaEngine, params={'table_name': table_name})

        total_cnt = resultSet.count(0)[0]
        for index, x in resultSet.iterrows():
            i = index + 1
            try:
                print(('|| >> Processing ... (' + str(i) + ' of ' + str(total_cnt) + ')'))
                d = [_f for _f in resultSet.part_sql[index].split(';') if _f]
                for sql in d:
                    dbEngine.execute(sql)

            except Exception as e:
                errorStr = '|| >> ERROR << (run_final_sql): ' + str(e)
                print(errorStr)
                raise

            id = str(resultSet.id[index])
            dba_partition_log_update(MetaEngine, id, table_name)

    except Exception as e:
        errorStr = '|| >> ERROR << (run_final_sql): ' + str(e)
        print(errorStr)
        raise


def usage():
    print('|| >> Usage: gcp_besting.py')
    print('|| >>        Create stage table insert and merge table.')
    print('|| >> ')
    print('|| >> Args: --MetaEngine          - SQLAlchemy Engine connection')
    print('|| >>       --schema_name         - The schema to connect to')
    print('|| >>       --table_name          - Name of Existing Table')
    print('|| >>       --truncate            - Truncate Base Fact table when Y is passed, default is without Truncate i.e.N, must have to pass source_data_2_best N')
    print('|| >>       --source_data_2_best  - When Y process will use source data to best this will only be used if replace_existing =Y')
    print('|| >>       --natural_key         - Columns to compare (comma separated) used for IDC and when replace_existing = Y is specified')
    print('|| >>       --generate_surr_key   - Pass Y or N default is N')
    print('|| >>       --surrogate_key       - Pass the surrogate Key Column NAME')
    print('|| >>       --retain_col_list     - columns used to retain value from base')
    print('|| >>       --partition_by_cols   - Comma delimited list of columns used for Partition By Clause')
    print('|| >>       --order_by_cols       - Comma delimited list used for OrderBy Clause of Row_Number Function')
    print('|| >>       --id_change_table     - default is cr_id_change')
    print('|| >>       --indiv_id_change_col - Indiv ID Change column')
    print('|| >>       --add_id_change_col   - Residence ID Change column')
    print('|| >>       --house_id_change_col - Household ID Change column')
    print(' || >>      --drop_stg_tables     - drop stg table')
    print(' || >>      --rebuild_threshold   - rebuild_threshold')


def run_dmc(MetaEngine, schema_name, table_name, natural_key, partition_by_cols, order_by_cols,
            truncate=None, source_data_2_best=None, generate_surr_key=None, surrogate_key=None,
            id_change_table=None, indiv_id_change_col=None, retain_col_list=None,
            add_id_change_col=None, house_id_change_col=None, drop_stg_tables=None, replace_existing=None,rebuild_threshold=100):
    #####################
    # It's Tricky to Rock
    #####################

    print('|| >> DMC Script Begin...')

    # Validate that we've got all the args needed
    if MetaEngine is None:
        print('|| >> ERROR << MetaEngine argument is required')
        usage()
        exit(InvalidArgsCode)
    if schema_name is None:
        print('|| >> ERROR << schema_name argument is required')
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
        retain_col_list = 'create_process_log_id'
    else:
        col_list = retain_col_list.split(',')
        check_bit = None
        for i in col_list:
            if i == 'create_process_log_id':
                check_bit = 'create_process_log_id'

        if check_bit == 'create_process_log_id':
            retain_col_list = retain_col_list
        else:
            retain_col_list = retain_col_list + ',create_process_log_id'

    print('|| >> Check for Previous Run')
    return_code = dmc_clear_log(MetaEngine, table_name)
    if return_code == '1':
        print('|| >> ERROR <<')
        exit(errorCode)
    else:
        print('|| >> No Previous Run still open. Continue...')


    print('|| >> Drop Stage Tables')
    drop_stgtbl(schema_name, table_name)
    print('|| >> Create Stage Tables')
    run_create_table(schema_name, table_name)

    print('|| >> Generating Necessary SQL Statements')
    print('|| >> Retain Process Logs')
    retain_processid(MetaEngine, schema_name, table_name, retain_col_list=retain_col_list, natural_key=natural_key)

    if (generate_surr_key == "Y") or (source_data_2_best == "Y"):
        print('|| >> Dedupe Stage Table')
        run_dedupe_stage_table(MetaEngine, schema_name, table_name, partition_by_cols, order_by_cols)
    else:
        print('|| >> Dedupe Stage Table flag will be set to N ...It will not dedupe stage insert table.')

    if generate_surr_key == "Y":
        print('|| >> Generate a Surrogate Key')
        run_gen_skey(MetaEngine, schema_name, table_name, natural_key, surrogate_key)
    else:
        print('|| >> Generate a Surrogate Key flag is N ...It will not generate surrogate key')

    run_idc(MetaEngine, schema_name, table_name, id_change_table, indiv_id_change_col, add_id_change_col, house_id_change_col)

    run_dedupe_stg(MetaEngine, schema_name, table_name, partition_by_cols, order_by_cols, source_data_2_best,
                   truncate, replace_existing, natural_key, id_change_table, indiv_id_change_col, add_id_change_col,
                   house_id_change_col,rebuild_threshold)

    print('|| >> Executing Generated SQL Statements')
    run_final_sql(MetaEngine, table_name)

    if drop_stg_tables == "Y":
        print('|| >> Cleaning up Temporary Tables')
        drop_stgtbl(schema_name, table_name)
        drop_instbl(schema_name, table_name)

    print('|| >> Table Load is Complete')
