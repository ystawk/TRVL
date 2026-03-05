CREATE OR REPLACE VIEW MARTECH_LOAD.VW__CDI_INPUT_FILTER_REQUESTS AS
/****************************************************************************************
* VIEW: MARTECH_LOAD.VW__CDI_INPUT_FILTER_REQUESTS
* PURPOSE: VIEW FOR CONTROL DATA FOR CDI
* CHANGE LOG:
* DATE          DEVELOPER         JIRA            DESCRIPTION
* ----          ---------         ----            -----------
* 2023-04-24    Y. TAWK           N/A             INITIAL VERSION
* 2024-04-18    J. WOODLAND       TRVES-740       add DSF2=Y
* 2024-04-26    Y. TAWK           TRVES-491       Set runNCOA=Y
*****************************************************************************************/
SELECT ARRAY_CONSTRUCT('returnKeyOutputFile=N','characterSet=LATIN_1','runNCOA=Y','runCNCOA=N','runGeocodeUS=N','runGeocodeCA=N','customizedCdi=Y','returnKbPersonName=N'
                      ,'returnKbPersonPcoa=N','returnKbPersonDob=N','pcoaCutoffDate=','maxPcoaDate=','runDNM=Y','runPrison=Y','lookupDatasourceIDs=Y','DSF2=Y') as ctl_options
;