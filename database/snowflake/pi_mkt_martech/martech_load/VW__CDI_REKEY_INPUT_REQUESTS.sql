CREATE OR REPLACE VIEW MARTECH_LOAD.VW__CDI_REKEY_INPUT_REQUESTS AS
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__CDI_REKEY_INPUT_REQUESTS
* PURPOSE: VIEW FOR CONTROL DATA FOR CDI
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-24    Y. TAWK           TRVL-491        INITIAL VERSION
*****************************************************************************************/
SELECT ARRAY_CONSTRUCT('returnKeyOutputFile=N','characterSet=LATIN_1','runNCOA=Y','runCNCOA=N','runGeocodeUS=N','runGeocodeCA=N','customizedCdi=Y','returnKbPersonName=N'
                      ,'returnKbPersonPcoa=N','returnKbPersonDob=N','pcoaCutoffDate=','maxPcoaDate=','runDNM=Y','runPrison=Y','lookupDatasourceIDs=Y','DSF2=Y') as ctl_options
;