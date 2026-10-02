import os 

current_dir = os.getcwd()
check_dir = "data/sales.csv"
if os.path.exist(check_dir) :
     print(f"path exist u can start wotking  { check _dir }")
else : 
    print ( f" the specifed path {check_dir} donst exist ")