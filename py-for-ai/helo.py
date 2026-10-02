import requests 
print(" hi ") 
response = requests.get("https://youtube.com")
print(response.status_code)


def cal (a  ) : 
    return a/0
try :
    cal(3) 
except Exception as c :
    print("this cant be done ")
finally : 
    print("cpde ends here ")    

class Dog :
    def dog_name(self , name , breed) :
        self.name=name
        self.breed = breed
        print(self.breed,self.name)
dog = Dog()
dog.dog_name("golden","labra")