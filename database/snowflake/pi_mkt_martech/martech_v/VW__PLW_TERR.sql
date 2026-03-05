CREATE OR REPLACE VIEW MARTECH_V.VW__PLW_TERR AS
/****************************************************************************************
* VIEW: MARTECH_V.VW__PLW_TERR
* PURPOSE: view Share for TERRITORY
* FLD ID : 30
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2023-04-03    Y. Tawk           N/A             Initial version
* 2024-02-05    A. WHITE          TRVES-606       RENAME VIEW VW__SHR_PLW_TERRITORY TO VW__PLW_TERR
*****************************************************************************************/
SELECT T.TERR_SYSKEY
     , T.PLW_CYC_DT
     , T.TERR_TYP
     , T.TERR_CD
     , T.TERR_CD1
     , T.TERR_CD2
     , T.LLOYDS_TERR_CD
     , T.LLOYDS_TERR_CD1
     , T.LLOYDS_TERR_CD2
     , T.PLW_PRDCT_CD
     , T.PLW_PRDCT_SBTYP_CD
     , T.IE_TYP
     , T.IE_SBTYP
     , T.TOIE_TYP
     , T.TOIE_SBTYP
     , T.RT_CTY
     , T.RT_ST_CD
     , T.RT_CNTY
     , T.RT_ZIP_CD5
     , T.TERR_DESC
     , T.CURR_RT_TERR_CD
     , T.CURR_RT_TERR_CD1
     , T.CURR_RT_TERR_CD2
     , T.CURR_GEO_TERR_CD
     , T.CURR_GEO_TERR_CD1
     , T.CURR_GEO_TERR_CD2
     , T.CURR_LLOYDS_TERR_CD
     , T.CURR_LLOYDS_TERR_CD1
     , T.CURR_LLOYDS_TERR_CD2
     , T.PRSE_HSE_NBR
     , T.PRSE_STR
     , T.PRSE_STR_SFX1
     , T.PRSE_STR_SFX2
     , T.PRSE_PRE_DIR_CD
     , T.PRSE_PST_DIR_CD
     , T.PRSE_UNIT_DESG
     , T.PRSE_UNIT_NBR
     , T.LOC_CTY
     , T.TERR_RESTMT_PROC_CD
     , T.FIPS_CNTY_CD
     , T.RT_STR_ADR
     , T.STR_ADR_LN2
     , T.PROP_TERR_CD
     , T.GRID_ID
     , T.GRID_CD
  FROM PI_RPSTRY_PLW_PROD.PLW_T.TERR T
;