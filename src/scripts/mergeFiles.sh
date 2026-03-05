#!/bin/sh
################################################################################
# Arguments
# location: Location of files to be merged
# filename: Name given to the new merged files. Filename will end with suffix _YYYYMMDD_merged
# filepattern: Pattern of file to be considered for the merge
# hasheader: flag indicating whether the files contain header or not. Possible values are Y and N.
#            If files have headers, a header line will be created in the merged file
# fileext: File extension of the newly created file
################################################################################
# Version      Date         Author          Comments
# V1.0         07/25/2022   Youssef T.      Initial Version
# V1.1         07/25/2023   Youssef T.      Added 3 digits padding to fileNumber
################################################################################

## Check the number of arguments is correct
if [ $# -lt 5 ];
then
  echo "[ERROR]: Not enough arguments provided. Enter file pattern."
  exit 1
fi


## Check files exist in the director with the specified pattern
#-------------------------
# Set the variables
#------------------------
location=$1
filename=$2
filepattern=$3
hasheader=$4
fileext=$5
datenow=`date +"%Y%m%d_%H%M%S"`
starttime=`date +%s`
counter=0
merge=2000
merged_directory=$location"merged/"
echo "file(s) location is : " $location
echo "Merged file(s) location is : " $merged_directory
echo "filepattern is : " $filepattern
echo "hasheader is : " $hasheader

# Check if files with pattern exist
files=(`find $location -maxdepth 1 -type f -name $filepattern`)
totalFiles=${#files[@]}
echo "total files is : $totalFiles"

if [ $totalFiles -eq 0 ]; then
   echo "No files with pattern $filepattern found. Exiting process"
   exit 0
fi

nbroffiles=$((($totalFiles/$merge) + ($totalFiles%$merge>0)))

echo "$totalFiles file(s) found. $nbroffiles merged files will be generated"

filecounter=0
fileNumber=0
rejectedFileCounter=0
echo "Starting the crunch ... "

# Loop over the files to be merged
for file in $location$filepattern;
do
  
  filecounter=$((filecounter+1))
  #counter to identify the file number. For every 400 files merged a new merged file will be created.
  orig_file_name=${file##*/}

  ##set the starting line based on the hasheader variable
  headerline=0
if [ $hasheader == "y" ]; then
   headerline=1
fi

  #get the total number of lines of the file
  total_lines=$(wc -l < $location$orig_file_name)
  
  #get the line number to be used in the splitting
  export split_lines=$(($total_lines-$headerline))
  ## check if 100 files been processed
  rem=$(($filecounter%$merge))
  if (($(($rem)) == 1));
  then
    echo "`expr $filecounter - 1` files(s) processed. Starting file `expr $fileNumber + 1`"
    counter=$((0))
  fi

  ## Check if counter is 0. Create empty file and add header if needed
  if [ $counter -eq 0 ];
  then
    fileNumber=$(($fileNumber+1))
    fileNumberPadded=$(printf "%03d" "$fileNumber")
    filewithpath=$merged_directory$filename"_"$datenow"_merged_$fileNumberPadded.$fileext"
    touch $filewithpath
    echo " file created : $filewithpath"
    head -n $(($headerline)) $location$orig_file_name >> $filewithpath
    
    ## increment counter
    counter=$((counter+1))
  fi
  
  #echo "Running file: " $orig_file_name
  # Merge the file starting from the first line to end of file except header line
  tail -n $split_lines $location$orig_file_name >> $filewithpath
  
done

## Remove original files (Not needed removal controlled in Tidal)
#rm  $location$filepattern

export endtime=`date +%s`
echo "======================================================"
echo "Number of processed files : $totalFiles "
echo "Number of rejected files : $rejectedFileCounter. Bad files location: $location../badFiles."
echo "Number of successful files : " `expr $totalFiles - $rejectedFileCounter`
echo "Number of Merged files : $fileNumber file(s) generated in" `expr $endtime - $starttime` " seconds."
echo "======================================================"
echo "Finished crunching the files ..."
exit 0
#EOF