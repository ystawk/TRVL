CREATE OR REPLACE VIEW MARTECH_V.VW__SHR_QQ_ADDR AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__SHR_QQ_ADDR
* PURPOSE: VIEW SHARE FOR QQ_ADDR
* FLD ID : 12
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-05-24    N. GAITHER        TRVES-410       INITIAL VERSION
* 2023-07-12    N. GAITHER        TRVES-561       ALL RECORDS SHOULD HAVE MATCH TO VW__SHR_QQ_MIWRAPPER
*****************************************************************************************/
SELECT 
    X.MIWRAPPER_SEQ_NUM
    ,X.EVENTSUBTYPE_SEQ_NUM
    ,X.INSUREDORPRINCIPAL_SEQ_NUM
    ,X.ADDR_SEQ_NUM
    ,X.ADDRTYPECD
    ,X.PVAL_ADDRTYPECD
    ,X.ADDR1
    ,X.ADDR2
    ,X.CITY
    ,X.UNITNUMBER
    ,X.POSTALCODE
    ,X.STATEPROVCD
    ,X.CYC_DT
FROM PI_EVNT_QTEVNT_PROD.QTEVNT_T.QCK_QUOTE_ADDR X
JOIN MARTECH_V.VW__SHR_QQ_MIWRAPPER Y
ON X.MIWRAPPER_SEQ_NUM = Y.MIWRAPPER_SEQ_NUM
;