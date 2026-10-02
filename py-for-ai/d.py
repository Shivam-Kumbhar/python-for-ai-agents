def cal(a , b ) : 
   return a*b 


def po(a,b) : 
    return a**b
result = cal(2,3)   
print(result) 
result = po(2,2) 
print(result)
# this is commnet in python 
a=10_000
print (a)
p="@"*5
print(p)
print(len(p))

def check (a , b ) : 
    if a>b:
        print(" a number is   {a}")
    else:
        print ( " b is greater  {b}" )     

check(2,3)
age = 18
c = True
drunk = False 
let = age >= 18 and c and not drunk
print (let)
name = "dave" 
s = f"hi how are u {name}"
print (f"hi how are u {name}")
a = [2,3,44,22]
for cheap in a :
    print(cheap)

my_list=["hi",1,"$",233]
for n in my_list:
    print(n)
print(my_list[3]) 
my_list[2]   
my_list[-2]
my_list.append("hey brother")
my_list[0:5]
my_list.remove("hey brother")
# Dictionaries
person = {
    "name" : "shivam" , "age " : 28
}
# person["name"]
del person["name"]
print (person["age"]) 
#tuple -- list but cant change 
hi = ("shivam " , 1, 3,443,True) 
hi[4]  # cant change the elemnt of it 
# set -- has no duplicate value 
ch ={11,22,22,43,54,54}
check1=set(ch)
print ( check1)
def greet () :
    print("hi")
greet()    


print("printing ") 
for i in range(3) :
      greet() 
def tri(bob) : 
    print (bob)      
   
tri(bob="hi")
def tri(bob) : 
  pass     
   
tri(bob="hi")