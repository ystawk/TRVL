CREATE OR REPLACE VIEW MARTECH_V.VW__MAXYMISER AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__MAXYMISER
* PURPOSE: VIEW SHARE FOR MAXYMISER
* FLD ID : 51
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-04    Y. TAWK           N/A             INITIAL VERSION
* 2024-01-23    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_MAXYMISER TO VW__MAXYMISER
*****************************************************************************************/
SELECT T.ACTATR
     , T.ACTTIMDT
     , T.ACTEXTVST1
     , T.ACTEXTVST2
     , T.ACTEXTVST3
     , T.ACTEXTVST4
     , T.ACTEXTVST5
     , T.ACTNM
     , T.ACTPG
     , T.ACTREFRRURL
     , T.ACTVAL
     , T.BRWSNM
     , T.BRWSVER
     , T.CMPGNNM
     , T.DEVTYP
     , T.GENTIMDT
     , T.DAYWK
     , T.GENEXTRLVST1
     , T.GENEXTRLVST2
     , T.GENEXTRLVST3
     , T.GENEXTRLVST4
     , T.GENEXTRLVST5
     , T.GENHR
     , T.GENID
     , T.PGURL
     , T.PARTDAY
     , T.CTY
     , T.CNTRY
     , T.METROAREAUS
     , T.RGN
     , T.ZIPUS
     , T.LCLSRVCPRVD
     , T.LCLACTTIMDT
     , T.LCLGENTIMDT
     , T.LCLDAYWK
     , T.LCLHR
     , T.LCLPARTDAY
     , T.OS
     , T.ELEMELEM1
     , T.PCDACCTTYP
     , T.PCINDUS
     , T.PCPRSNL
     , T.PCTRFFSRC
     , T.PCCRIT10
     , T.PCCRIT11
     , T.PCCRIT12
     , T.PCCRIT13
     , T.PCCRIT14
     , T.PCCRIT15
     , T.PCCRIT16
     , T.PCCRIT17
     , T.PCCRIT18
     , T.PCCRIT19
     , T.PCCRIT2
     , T.PCCRIT20
     , T.PCCRIT3
     , T.PCCRIT4
     , T.PCCRIT5
     , T.PCCRIT6
     , T.PCCRIT7
     , T.PCCRIT8
     , T.PCCRIT9
     , T.SCRRSLV
     , T.SEGRGRULE
     , T.REFRRDOM
     , T.TRFFSRC
     , T.TGTGRP
     , T.TSTMTHD
     , T.NEWVSRTN
     , T.VSTID
     , T.WXCOND
     , T.TEMPRRNG
     , T.SRCLOADDT
     , T.SRCFILE
     , T.LOADDT
     , T.ORIGFILENM
     , T.TBLID
  FROM EDA_CDO_MAXYMISER_PROD.MAXYMISER_T.PI_MKT_CMPGN_TST T
;