CREATE OR REPLACE VIEW MARTECH_V.VW__GA360 AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__GA360
* PURPOSE: VIEW SHARE FOR GA360
* FLD ID : 67
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-07-27    N.GAITHER         TRVES-568       INITIAL VERSION
* 2024-01-23    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_GA360 TO VW__GA360
*****************************************************************************************/
SELECT T.STGP_GA360_PROP_SYSKEY
     , T.FULL_VST_ID
     , T.VST_ID
     , T.VST_NBR
     , T.VST_STRT_TM
     , T.PROP_NM
     , T.SRC_SYS_CD
     , T.BTCH_CYC_DT
     , T.ROW_INSRT_TS
     , T.ROW_UPDT_TS
     , T.CHNL_GRP
     , T.CLI_ID
     , T.CSTM_DMNSN
     , T.DT
     , T.DEVC
     , T.GEO_NTWK
     , T.HIT
     , T.PRVCY_INFO
     , T.SOC_NGAGE_TYP
     , T.TOT
     , T.TRFF_SRC
     , T.USER_ID
FROM EDA_CDO_WEBANLY_PROD.WEBANLY_T.STGP_GA360_PROP T;