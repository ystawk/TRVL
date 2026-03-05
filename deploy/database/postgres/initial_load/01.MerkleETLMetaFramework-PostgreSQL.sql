--MerkleETLMetaFramework-PostgreSQL.sql
CREATE TABLE PUBLIC.BATCH
( 
    batch_id           serial  PRIMARY KEY ,
    batch_name         varchar(50), 
    batch_description  varchar(255), 
    batch_type         varchar(50), 
    batch_rows         bigint , 
    batch_status       varchar(50), 
    status_message     varchar(255), 
    start_time         timestamp    ,
    end_time           timestamp    ,
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

CREATE TABLE PUBLIC.DATA_FILE
( 
    file_id            serial  PRIMARY KEY ,
    object_id          bigint , 
    file_pattern       varchar(100)   ,
    file_date          timestamp    ,
    file_received_date timestamp    ,
    file_status        varchar(50), 
    file_byte_size     bigint , 
    filename           varchar(255), 
    expected_row_count bigint , 
    row_count          bigint , 
    fm_file_id         bigint , 
    fm_good_record_count bigint , 
    fm_error_record_count bigint , 
    stg_good_record_count bigint , 
    file_path          varchar(1000), 
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

CREATE TABLE PUBLIC.BATCH_DATA_FILE
( 
    batch_data_object_id serial  PRIMARY KEY ,
    batch_id           bigint , 
    file_id            bigint , 
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);


CREATE TABLE PUBLIC.DATA_OBJECT
( 
    object_id          serial  PRIMARY KEY ,
    object_name        varchar(50), 
    object_type        varchar(50), 
    object_description varchar(255), 
    database_name      varchar(50), 
    schema_name        varchar(50), 
    filename_pattern   varchar(255), 
    filename_extension varchar(50), 
    control_file_flag  varchar(1), 
    control_file_pattern varchar(255), 
    control_file_extension varchar(50), 
    encryption_flag    varchar(1), 
    encryption_type    varchar(50), 
    compression_flag   varchar(1), 
    compression_type   varchar(50), 
    file_encoding      varchar(20), 
    column_delimiter   varchar(5), 
    row_delimiter      varchar(4), 
    field_count        int , 
    header_row_count   int , 
    footer_row_count   int , 
    record_length      int , 
    file_format        varchar(20), 
    text_qualifier     varchar(10), 
    error_row_threshold_pct smallint , 
    required_ind       varchar(1), 
    file_transfer_method varchar(500), 
    landing_directory  varchar(500), 
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

CREATE TABLE PUBLIC.EXTRACT_CONFIG
( 
    extract_id         bigint NOT NULL ,
    extract_name       varchar(30), 
    extract_type       varchar(30) NULL,
    target_schema      varchar(100) NULL,
    target_object      varchar(100) NULL,
    location           varchar(100)   ,
    file_name          varchar(100)   ,
    file_name_has_datetime_ind varchar(1) DEFAULT   'Y',
    format_type        varchar(30), 
    compression_str    varchar(30) DEFAULT   'GZIP',
    record_delimiter   varchar(30) DEFAULT   'NONE',
    field_delimiter    varchar(30) DEFAULT   '|',
    file_extension     varchar(30), 
    escape_character   varchar(30) DEFAULT   'NONE',
    escape_unenclosed_field varchar(30) DEFAULT   'NONE',
    date_format        varchar(30) DEFAULT   'AUTO',
    time_format        varchar(30) DEFAULT   'AUTO',
    timestamp_format   varchar(30) DEFAULT   'AUTO',
    binary_format      varchar(30) DEFAULT   'UTF-8',
    field_optionally_enclosed_by varchar(30) DEFAULT   '"',
    null_if            varchar(75) DEFAULT   'NONE',
    overwrite          varchar(30) DEFAULT   'TRUE',
    single             varchar(30) DEFAULT   'FALSE',
    max_file_size      bigint  NULL DEFAULT  5368709120,
    object_schema      varchar(75), 
    object_name        varchar(75), 
    sqlquery           varchar(4000), 
    header             varchar(30), 
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

ALTER TABLE PUBLIC.EXTRACT_CONFIG
    ADD  PRIMARY KEY   (extract_id);
	
CREATE TABLE PUBLIC.FILE_STATUS_LKP
( 
    file_status        varchar(50)  NOT NULL ,
    file_status_id     int , 
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

ALTER TABLE PUBLIC.FILE_STATUS_LKP
    ADD  PRIMARY KEY (file_status);
CREATE TABLE PUBLIC.PROCESS
( 
    process_id         serial  PRIMARY KEY ,
    parent_process_id  bigint , 
    process_name       varchar(100)   ,
    process_folder     varchar(100)   ,
    process_qualifier  varchar(250), 
    process_type       varchar(50), 
    process_group      varchar(50), 
    process_text       varchar(4000), 
    process_path       varchar(100)   ,
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

CREATE TABLE PUBLIC.PROCESS_LOG
( 
    process_log_id     serial  PRIMARY KEY ,
    process_id         bigint , 
    source_id          bigint , 
    target_id          bigint , 
    src_file_id        bigint , 
    tgt_file_id        bigint , 
    process_execute_id bigint , 
    start_time         timestamp    ,
    end_time           timestamp    ,
    inserted_rows      bigint , 
    updated_rows       bigint , 
    deleted_rows       bigint , 
    error_row_count    bigint , 
    status             varchar(50), 
    status_message     varchar(255), 
    batch_id           bigint , 
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);
CREATE TABLE PUBLIC.PROVIDER
( 
    provider_id        serial  PRIMARY KEY ,
    provider_name      varchar(50), 
    provider_code      varchar(20), 
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

CREATE TABLE PUBLIC.RECEIVER
( 
    receiver_id        serial  PRIMARY KEY ,
    receiver_name      varchar(50), 
    receiver_code      varchar(20), 
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

CREATE TABLE PUBLIC.SOURCE
( 
    source_id          BIGINT PRIMARY KEY,
    provider_id        int , 
    source_code        varchar(50), 
    source_type        varchar(50), 
    category           varchar(50), 
    sub_category       varchar(50), 
    source_system_name varchar(50), 
    feed_cd            varchar(50), 
    stage_name         varchar(256), 
    count_threshold    int , 
    filelist_filename  varchar(50), 
    cr_flag            varchar(1), 
    cr_rekey_flag      char(1),
    receipt_frequency  varchar(20), 
    receipt_day        int , 
    receipt_time       time(6), 
    post_validation_sql char(18),
    purge_type         varchar(50),
    purge_max_length   int ,
    purge_max_length_type varchar(50)  NULL,	
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);


CREATE TABLE PUBLIC.SOURCE_FEED
( 
    source_id          bigint  NOT NULL ,
    validate_prior_to_load_ind varchar(1), 
    compression_str    varchar(30), 
    date_format        varchar(30), 
    time_format        varchar(30), 
    timestamp_format   varchar(30), 
    escape_char        varchar(5), 
    escape_unenclosed_field varchar(5), 
    trim_space         varchar(5), 
    null_if            varchar(30), 
    error_on_column_count_mismatch varchar(5), 
    on_error           varchar(30), 
    purge_str          varchar(5), 
    return_failed_only varchar(5), 
    enforce_length     varchar(5), 
    truncatecolumns    varchar(5), 
    force_str              varchar(5), 
    acceptinvchars     varchar(5),
    target_object_name varchar(50), 
    add_record_id_ind  varchar(1), 
    split_filename_pattern varchar(85), 
    strip_outer_element varchar(5),
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

ALTER TABLE PUBLIC.SOURCE_FEED
    ADD  PRIMARY KEY   (source_id);
CREATE TABLE PUBLIC.SOURCE_FEED_COLUMN
( 
    column_id          bigint  NOT NULL ,
    source_id          bigint  NOT NULL ,
    ordinal_position   int , 
    column_name        varchar(75), 
    data_type          varchar(30), 
    max_length         int , 
    scale              int , 
    fixed_width_start_position int , 
    fixed_width_length int , 
    column_property    varchar(100)   ,
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

ALTER TABLE PUBLIC.SOURCE_FEED_COLUMN
    ADD  PRIMARY KEY   (column_id,source_id);
CREATE TABLE PUBLIC.SOURCE_FEED_COLUMN_VALUE
( 
    column_id          bigint  NOT NULL ,
    column_value       varchar(200)  NOT NULL ,
    source_id          bigint  NOT NULL ,
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

ALTER TABLE PUBLIC.SOURCE_FEED_COLUMN_VALUE
    ADD  PRIMARY KEY   (column_id ,column_value ,source_id);
CREATE TABLE PUBLIC.SOURCE_RANK
( 
    source_rank        int  NOT NULL ,
    source_id          bigint  NOT NULL ,
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

ALTER TABLE PUBLIC.SOURCE_RANK
    ADD  PRIMARY KEY   (source_rank,source_id);
CREATE TABLE PUBLIC.TARGET
( 
    target_id          bigint PRIMARY KEY,
    target_name        varchar(50)  NULL,
    receiver_id        int , 
    target_type        varchar(50), 
    category           varchar(50), 
    sub_category       varchar(50), 
    delivery_frequency varchar(20), 
    delivery_day       int , 
    delivery_time      time(6), 
    purge_type         varchar(50), 
    purge_column       varchar(50), 
    purge_max_length   int , 
    purge_max_length_type varchar(50)  NULL,
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user
);

CREATE TABLE public.source_view_incremental (
	source_id int8 NULL,
	source_code varchar(50) NULL,
	input_sql varchar(1000) NULL,
	column_name varchar(75) NULL,
	last_pull_date varchar(50) NULL,
	CONSTRAINT source_view_incremental_source_id_fkey FOREIGN KEY (source_id) REFERENCES public."source"(source_id)
);

CREATE TABLE PUBLIC.TARGET_VIEW
( 
    target_id          bigint  NOT NULL ,
    view_name          varchar(100)   ,
    source_object_name varchar(100)   ,
    stage_table_name   varchar(100)   ,
    mdb_table_name     varchar(100)   ,
    full_refresh_ind   varchar(1), 
    cr_ind             varchar(1), 
    archive_table_ind  varchar(1), 
    fact_or_dimension  varchar(10), 
    dynamic_view_ind   varchar(1), 
    natural_key        varchar(100)   ,
    order_by_cols      varchar(500), 
    surrogate_key      varchar(100)   ,
    generate_surr_key_ind varchar(1), 
    static_view_sql    varchar(4000), 
    archive_ret_copies int , 
    source_data_2_best varchar(1), 
    partition_by_cols  varchar(500)   ,
    indiv_id_change_col varchar(100)   ,
    add_id_change_col  varchar(100)   ,
    house_id_change_col varchar(100)   ,
	site_id_change_col varchar(100)   ,
    batch_name         varchar(100)   ,
    check_existing     varchar(1), 
    replace_existing   varchar(1), 
    batch_table        varchar(100)   ,
    id_change_table    varchar(100)   ,
    retain_col_list    varchar(100)   ,
    drop_stg_tables    varchar(1), 
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

ALTER TABLE PUBLIC.TARGET_VIEW
    ADD  PRIMARY KEY   (target_id);
CREATE TABLE PUBLIC.TARGET_VIEW_COLUMN_OVERRIDE
( 
    view_name          varchar(100)  NOT NULL ,
    column_name        varchar(100)  NOT NULL ,
    target_id          bigint  NOT NULL ,
    mdb_table_name     varchar(100)   ,
    transformation_sql varchar(1000), 
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by         varchar(100) default user   
);

ALTER TABLE PUBLIC.TARGET_VIEW_COLUMN_OVERRIDE
    ADD  PRIMARY KEY   (view_name,column_name,target_id);

CREATE TABLE PUBLIC.EXTRACT_DATA_FILE
(
    extract_file_id    serial  PRIMARY KEY ,
    extract_id         bigint,    -- CAP 2/20/22 change from object_id
    extract_filename   varchar(255),
    file_status        varchar(50),
    batch_id           bigint,
    record_count       bigint,
    created_date       timestamp    default now(),
    created_by         varchar(100) default user, 
    modified_date      timestamp    default now(),
    modified_by        varchar(100) default user
);



ALTER TABLE PUBLIC.EXTRACT_DATA_FILE
    ADD  FOREIGN KEY (file_status) REFERENCES PUBLIC.FILE_STATUS_LKP(file_status);
--CAP 2/20/22 change
ALTER TABLE PUBLIC.EXTRACT_DATA_FILE
    ADD  FOREIGN KEY (extract_id) REFERENCES PUBLIC.EXTRACT_CONFIG(extract_id);
ALTER TABLE PUBLIC.EXTRACT_CONFIG
    ADD  FOREIGN KEY (extract_id) REFERENCES PUBLIC.DATA_OBJECT(object_id);
--change end
ALTER TABLE PUBLIC.EXTRACT_DATA_FILE
    ADD  FOREIGN KEY (batch_id) REFERENCES  PUBLIC.BATCH(batch_id);


ALTER TABLE PUBLIC.DATA_FILE
    ADD  FOREIGN KEY (file_status) REFERENCES  PUBLIC.FILE_STATUS_LKP(file_status);

ALTER TABLE PUBLIC.DATA_FILE
    ADD  FOREIGN KEY (file_status) REFERENCES  PUBLIC.FILE_STATUS_LKP(file_status);

ALTER TABLE PUBLIC.DATA_FILE
    ADD  FOREIGN KEY (object_id) REFERENCES  PUBLIC.DATA_OBJECT(object_id);


ALTER TABLE PUBLIC.BATCH_DATA_FILE
    ADD  FOREIGN KEY (batch_id) REFERENCES  PUBLIC.BATCH(batch_id);

ALTER TABLE PUBLIC.BATCH_DATA_FILE
    ADD  FOREIGN KEY (file_id) REFERENCES  PUBLIC.DATA_FILE(file_id);


ALTER TABLE PUBLIC.PROCESS
    ADD  FOREIGN KEY (parent_process_id) REFERENCES  PUBLIC.PROCESS(process_id);


ALTER TABLE PUBLIC.PROCESS_LOG
    ADD  FOREIGN KEY (process_id) REFERENCES  PUBLIC.PROCESS(process_id);

ALTER TABLE PUBLIC.PROCESS_LOG
    ADD  FOREIGN KEY (tgt_file_id) REFERENCES  PUBLIC.DATA_FILE(file_id);

ALTER TABLE PUBLIC.PROCESS_LOG
    ADD  FOREIGN KEY (src_file_id) REFERENCES  PUBLIC.DATA_FILE(file_id);

ALTER TABLE PUBLIC.PROCESS_LOG
    ADD  FOREIGN KEY (source_id) REFERENCES  PUBLIC.DATA_OBJECT(object_id);

ALTER TABLE PUBLIC.PROCESS_LOG
    ADD  FOREIGN KEY (target_id) REFERENCES  PUBLIC.DATA_OBJECT(object_id);


ALTER TABLE PUBLIC.SOURCE
    ADD  FOREIGN KEY (provider_id) REFERENCES  PUBLIC.PROVIDER(provider_id);

ALTER TABLE PUBLIC.SOURCE
    ADD  FOREIGN KEY (source_id) REFERENCES  PUBLIC.DATA_OBJECT(object_id);




ALTER TABLE PUBLIC.SOURCE_FEED
    ADD  FOREIGN KEY (source_id) REFERENCES  PUBLIC.SOURCE(source_id);


ALTER TABLE PUBLIC.SOURCE_FEED_COLUMN
    ADD  FOREIGN KEY (source_id) REFERENCES  PUBLIC.SOURCE_FEED(source_id);


ALTER TABLE PUBLIC.SOURCE_FEED_COLUMN_VALUE
    ADD  FOREIGN KEY (column_id,source_id) REFERENCES  PUBLIC.SOURCE_FEED_COLUMN(column_id,source_id);


ALTER TABLE PUBLIC.SOURCE_RANK
    ADD  FOREIGN KEY (source_id) REFERENCES  PUBLIC.SOURCE(source_id);


ALTER TABLE PUBLIC.TARGET
    ADD  FOREIGN KEY (receiver_id) REFERENCES  PUBLIC.RECEIVER(receiver_id);

ALTER TABLE PUBLIC.TARGET
    ADD  FOREIGN KEY (target_id) REFERENCES  PUBLIC.DATA_OBJECT(object_id);


ALTER TABLE PUBLIC.TARGET_VIEW
    ADD  FOREIGN KEY (target_id) REFERENCES  PUBLIC.TARGET(target_id);


ALTER TABLE PUBLIC.TARGET_VIEW_COLUMN_OVERRIDE
    ADD  FOREIGN KEY (target_id) REFERENCES  PUBLIC.TARGET_VIEW(target_id);
