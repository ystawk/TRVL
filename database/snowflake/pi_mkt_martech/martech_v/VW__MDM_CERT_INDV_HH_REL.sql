create or replace view MARTECH_V.VW__MDM_CERT_INDV_HH_REL(
	MDM_PERS_ID,
	MDM_HID,
	CERT_INDV_HH_REL_SQ_NBR,
	ROW_STRT_TMSTMP,
	ROW_END_TMSTMP,
	CDC_CD,
	PRTY_GRP_ID,
	PRTY_GRP_TYP_CD,
	LOAD_TMSTMP
) as
/****************************************************************************************
* VIEW: MARTECH_V.VW__MDM_CERT_INDV_HH_REL
* PURPOSE: view Share for CERT_INDV_HH_REL
* FLD ID : 
* Change Log:
* Date          Developer         Jira            Description
* ----          ---------         ----            -----------
* 2024-01-25    J. Woodland       TRVES-703       Initial version
*****************************************************************************************/
SELECT 
    MDM_PERS_ID,
    MDM_HID,
    CERT_INDV_HH_REL_SQ_NBR,
    ROW_STRT_TMSTMP,
    ROW_END_TMSTMP,
    CDC_CD,
    PRTY_GRP_ID,
    PRTY_GRP_TYP_CD,
    LOAD_TMSTMP
FROM PI_EVNT_INDEVNT_PROD.INDEVNT_T.CERT_INDV_HH_REL;