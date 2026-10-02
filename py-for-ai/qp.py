# working with the api here 
import requests 

def ap(longi , lati) :
       
        url = f"https://api.open-meteo.com/v1/forecast?latitude={lat}&longitude={longi}&current=temperature_2m"
        res = requests.get(url)
        info = res.json()
    #    print(info)
        data = info["current"]["temperature_2m"]
        print(data)

print ("satara")
ap(74.00,17.69) 
