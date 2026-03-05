DELETE FROM MARTECH_T.ADDR_TYPE;

INSERT INTO MARTECH_T.ADDR_TYPE (ADDR_TYPE_CODE, ADDR_TYPE_DESC)
VALUES ('MAIL', 'Mailing')
     , ('RES', 'Residence')
     , ('GAR', 'Garaging')
     , ('ADDLINT', 'Additional Interest')
     , ('ASSTLIV', 'Assisted Living')
     , ('SCRMAIL', 'Score Mailing')
     , ('SCRRES', 'Score Residence')
     , ('STAWAY', 'Student Away')
;