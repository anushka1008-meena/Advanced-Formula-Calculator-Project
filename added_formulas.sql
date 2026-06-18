use formuladb;
INSERT INTO FormulaMaster
(Subject, FormulaName, InputFields, FormulaExpression)
VALUES

('Maths',
'Simple Interest',
'Principal,Rate,Time',
'(Principal*Rate*Time)/100'),

('Maths',
'Average Of 3 Numbers',
'A,B,C',
'(A+B+C)/3'),

('Maths',
'Triangle Area',
'Base,Height,Factor',
'Factor*Base*Height'),

('Physics',
'Potential Energy',
'Mass,Gravity,Height',
'Mass*Gravity*Height'),

('Physics',
'Heat Energy',
'Mass,SpecificHeat,TemperatureChange',
'Mass*SpecificHeat*TemperatureChange'),

('Physics',
'Gravitational Force',
'Mass1,Mass2,Distance',
'(6.67*(10**-11)*Mass1*Mass2)/(Distance**2)');

select * from FormulaMaster