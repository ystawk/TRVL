CREATE OR REPLACE VIEW MARTECH_V.VW__QCK_QUOTE_MIWRAPPER AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__QCK_QUOTE_MIWRAPPER
* PURPOSE: view Share for QUICK QUOTE WRAPPER
* FLD ID : 8
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
* 2024-01-24    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_QQ_MIWRAPPER TO VW__QCK_QUOTE_MIWRAPPER
*****************************************************************************************/
SELECT MIWRAPPER_SEQ_NUM
     , APPLICATIONNAME
     , APPLICATIONVERSION
     , APPLICATIONSERVER
     , EVENTCRTNTMSTMP
     , EVENTID
     , EVENTTYPE
     , CORRELATIONID
     , CUSTOMTAG1
     , CUSTOMTAG2
     , DECISIONNAME
     , DECISIONPATHLKUPID
     , PATHNAME
     , PROSPECTID
     , CONS_BRIDGE_TOKEN_ID
     , MACHINEID
     , SCRSZCATGYNM
     , SOURCE_PARTNER_NM
     , SRCAPPLCDVERNBR
     , WEBQUOTEAPPLICATION
     , WEBQUOTEEVENTCODE
     , WEBQUOTEEVENTDESCRIPTION
     , WEBQUOTEEVENTPRODUCERCODE
     , WEBQUOTEEVENTSPONSORID
     , WEBQUOTEEVENTTYPE
     , CYC_DT
  FROM PI_EVNT_QTEVNT_PROD.QTEVNT_T.QCK_QUOTE_MIWRAPPER
 WHERE EVENTCRTNTMSTMP >= '2022-11-01'
;