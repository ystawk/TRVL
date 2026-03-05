CREATE OR REPLACE VIEW MARTECH_LOAD.VW__INPUT_QQ_PERSON_DRIVER AS 
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__INPUT_QQ_PERSON_DRIVER
* PURPOSE: INPUT VIEW FOR QQ_PERSON_DRIVER
* FLD ID : 11
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-10    N. GAITHER        N/A             INITIAL VERSION
* 2023-06-06    N. GAITHER        TRVES-414       REMOVED NON-CR RELATED COLUMNS
* 2023-08-10    N. GAITHER        N/A             CHANGED TO USE THE SHARED VIEW
*****************************************************************************************/
SELECT 
    X.MIWRAPPER_SEQ_NUM
    ,X.EVENTSUBTYPE_SEQ_NUM
    ,X.PERSDRIVER_SEQ_NUM
    ,X.BIRTHDT
    ,X.GIVENNAME
    ,X.NAMESUFFIX
    ,X.OTHERGIVENNAME
    ,X.SURNAME
    ,Y.EVENTCRTNTMSTMP
FROM PI_EVNT_QTEVNT_PROD.QTEVNT_T.QCK_QUOTE_PERSDRIVER X
JOIN MARTECH_V.VW__QCK_QUOTE_MIWRAPPER Y
ON X.MIWRAPPER_SEQ_NUM = Y.MIWRAPPER_SEQ_NUM
;