use formuladb;
CREATE TABLE FormulaMaster
(
    ID INT IDENTITY(1,1) PRIMARY KEY,

    Subject VARCHAR(50) NOT NULL,

    FormulaName VARCHAR(100) NOT NULL,

    InputFields VARCHAR(500) NOT NULL,

    FormulaExpression VARCHAR(500) NOT NULL
);