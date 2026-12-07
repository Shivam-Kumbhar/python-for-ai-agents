CREATE TABLE my_students1(  
    id int NOT NULL PRIMARY KEY GENERATED ALWAYS AS IDENTITY,
    create_time DATE,
    name VARCHAR(255),
    roll INT  NOT NULL ,
    branch VARCHAR(50) DEFAULT 'Inforamtion Technology' ,
    marks NUMERIC(10,2) NOT NULL ,
    phone VARCHAR(10) NOT NULL
);
COMMENT ON TABLE my_students IS 'my frist sample db to test';
COMMENT ON COLUMN my_students.name IS 'column of student name ';


 INSERT INTO my_students (name, roll, branch, marks,    
    phone, create_time) VALUES
    ('Shivam Patel', 101, 'Inforamtion Technology', 92.50, 
    '9876543210', CURRENT_DATE),
    ('Aarav Sharma', 102, 'Computer Science', 84.75,       
    '9822012345', CURRENT_DATE - 2),
    ('Priya Deshmukh', 103, 'Inforamtion Technology',      
    78.40, '9811223344', CURRENT_DATE - 5),
    ('Rohan Kulkarni', 104, 'Electronics', 65.50,          
    '9765432109', CURRENT_DATE - 1),
    ('Ananya Gupta', 105, 'Inforamtion Technology', 95.80, 
    '9988776655', CURRENT_DATE);  

SELECT DISTINCT name ,roll , create_time, phone FROM my_students 
SELECT DISTINCT COUNT (*) FROM my_students 
SELECT  COUNT (DISTINCT(branch)) FROM my_students
SELECT DISTINCT (name,marks) FROM my_students
WHERE marks>85 
ORDER BY marks ASC ;
WHERE roll IN (101,102,103);
WHERE name ILIKE '%deshmukh%'   