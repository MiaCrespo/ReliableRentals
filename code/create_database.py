
import sqlite3

# Connect to SQLite
conn = sqlite3.connect("reliable_rentals.db")
cursor = conn.cursor()

# Turn on foreign keys
cursor.execute("PRAGMA foreign_keys = ON")


# Outlet table
cursor.execute("""
CREATE TABLE IF NOT EXISTS Outlet (
    outletNo INTEGER PRIMARY KEY CHECK(outletNo > 0),
    street TEXT NOT NULL CHECK(length(street) BETWEEN 1 AND 50),
    city TEXT NOT NULL CHECK(length(city) BETWEEN 1 AND 50),
    postcode TEXT NOT NULL CHECK(length(postcode) > 0),
    phoneNo TEXT NOT NULL UNIQUE
        CHECK(length(phoneNo) BETWEEN 1 AND 15
              AND phoneNo NOT GLOB '*[^0-9]*'),
    faxNo TEXT NOT NULL UNIQUE
        CHECK(length(faxNo) BETWEEN 1 AND 15
              AND faxNo NOT GLOB '*[^0-9]*')
)
""")


# Vehicle table
cursor.execute("""
CREATE TABLE IF NOT EXISTS Vehicle (
    regNo TEXT PRIMARY KEY NOT NULL
        CHECK(length(regNo) BETWEEN 1 AND 10
              AND regNo NOT GLOB '*[^a-zA-Z0-9]*'),
    model TEXT NOT NULL CHECK(length(model) BETWEEN 1 AND 50),
    make TEXT NOT NULL CHECK(length(make) BETWEEN 1 AND 50),
    engineSize REAL NOT NULL CHECK(engineSize BETWEEN 0.8 AND 8.0),
    capacity INTEGER NOT NULL CHECK(capacity BETWEEN 1 AND 60),
    currentMileage INTEGER NOT NULL CHECK(currentMileage >= 0),
    dailyHireRate REAL NOT NULL CHECK(dailyHireRate > 0),
    outletNo INTEGER NOT NULL,

    FOREIGN KEY (outletNo) REFERENCES Outlet(outletNo)
        ON UPDATE CASCADE
        ON DELETE NO ACTION
)
""")


# Client table
cursor.execute("""
CREATE TABLE IF NOT EXISTS Client (
    clientNo INTEGER PRIMARY KEY CHECK(clientNo > 0),
    fName TEXT NOT NULL CHECK(length(fName) BETWEEN 1 AND 50),
    lName TEXT NOT NULL CHECK(length(lName) BETWEEN 1 AND 50),
    street TEXT NOT NULL CHECK(length(street) BETWEEN 1 AND 50),
    city TEXT NOT NULL CHECK(length(city) BETWEEN 1 AND 50),
    postcode TEXT NOT NULL CHECK(length(postcode) > 0),
    phoneNo TEXT NOT NULL
        CHECK(length(phoneNo) BETWEEN 1 AND 15
              AND phoneNo NOT GLOB '*[^0-9]*'),
    DOB TEXT NOT NULL
        CHECK(DOB GLOB '????-??-??'
              AND date(DOB, '+0 days') IS NOT NULL
              AND date(DOB, '+0 days') = DOB),
    drivingLicenseNo TEXT NOT NULL UNIQUE
        CHECK(length(drivingLicenseNo) > 0)
)
""")


# Hire Agreement table
cursor.execute("""
CREATE TABLE IF NOT EXISTS HireAgreement (
    hireNo INTEGER PRIMARY KEY CHECK(hireNo > 0),
    dateStart TEXT NOT NULL
        CHECK(dateStart GLOB '????-??-??'
              AND date(dateStart, '+0 days') IS NOT NULL
              AND date(dateStart, '+0 days') = dateStart),
    dateReturn TEXT NOT NULL
        CHECK(dateReturn GLOB '????-??-??'
              AND date(dateReturn, '+0 days') IS NOT NULL
              AND date(dateReturn, '+0 days') = dateReturn),
    mileageBefore INTEGER NOT NULL CHECK(mileageBefore >= 0),
    mileageAfter INTEGER
        CHECK(mileageAfter IS NULL OR mileageAfter >= mileageBefore),
    clientNo INTEGER NOT NULL,
    regNo TEXT NOT NULL,

    UNIQUE(regNo, dateStart),

    CHECK(dateReturn >= dateStart),

    FOREIGN KEY (clientNo) REFERENCES Client(clientNo)
        ON UPDATE CASCADE
        ON DELETE NO ACTION,

    FOREIGN KEY (regNo) REFERENCES Vehicle(regNo)
        ON UPDATE CASCADE
        ON DELETE NO ACTION
)
""")


# Staff table
cursor.execute("""
CREATE TABLE IF NOT EXISTS Staff (
    staffNo INTEGER PRIMARY KEY CHECK(staffNo > 0),
    fName TEXT NOT NULL CHECK(length(fName) BETWEEN 1 AND 50),
    lName TEXT NOT NULL CHECK(length(lName) BETWEEN 1 AND 50),
    street TEXT NOT NULL CHECK(length(street) BETWEEN 1 AND 50),
    city TEXT NOT NULL CHECK(length(city) BETWEEN 1 AND 50),
    postcode TEXT NOT NULL CHECK(length(postcode) > 0),
    homePhoneNo TEXT
        CHECK(homePhoneNo IS NULL OR
              (length(homePhoneNo) BETWEEN 1 AND 15
               AND homePhoneNo NOT GLOB '*[^0-9]*')),
    DOB TEXT NOT NULL
        CHECK(DOB GLOB '????-??-??'
              AND date(DOB, '+0 days') IS NOT NULL
              AND date(DOB, '+0 days') = DOB),
    sex TEXT NOT NULL CHECK(sex IN ('M', 'F', 'X')),
    dateJoined TEXT NOT NULL
        CHECK(dateJoined GLOB '????-??-??'
              AND date(dateJoined, '+0 days') IS NOT NULL
              AND date(dateJoined, '+0 days') = dateJoined),
    jobTitle TEXT NOT NULL
        CHECK(jobTitle IN ('Manager', 'Assistant', 'Mechanic', 'Clerk')),
    salary REAL NOT NULL CHECK(salary > 0),
    outletNo INTEGER NOT NULL,

    FOREIGN KEY (outletNo) REFERENCES Outlet(outletNo)
        ON UPDATE CASCADE
        ON DELETE NO ACTION
)
""")


# One manager per outlet
cursor.execute("""
CREATE UNIQUE INDEX IF NOT EXISTS one_manager_per_outlet
ON Staff(outletNo)
WHERE jobTitle = 'Manager'
""")


# Staff must be at least 18
cursor.executescript("""
CREATE TRIGGER IF NOT EXISTS check_staff_age_insert
BEFORE INSERT ON Staff
WHEN NEW.dateJoined < date(NEW.DOB, '+18 years')
BEGIN
    SELECT RAISE(ABORT, 'Staff must be at least 18 when joining');
END;

CREATE TRIGGER IF NOT EXISTS check_staff_age_update
BEFORE UPDATE ON Staff
WHEN NEW.dateJoined < date(NEW.DOB, '+18 years')
BEGIN
    SELECT RAISE(ABORT, 'Staff must be at least 18 when joining');
END;
""")


# Clients must be at least 21 to rent
cursor.executescript("""
CREATE TRIGGER IF NOT EXISTS check_client_age_insert
BEFORE INSERT ON HireAgreement
WHEN EXISTS (
    SELECT 1 FROM Client
    WHERE clientNo = NEW.clientNo
    AND NEW.dateStart < date(DOB, '+21 years')
)
BEGIN
    SELECT RAISE(ABORT, 'Client must be at least 21 to rent');
END;

CREATE TRIGGER IF NOT EXISTS check_client_age_update
BEFORE UPDATE ON HireAgreement
WHEN EXISTS (
    SELECT 1 FROM Client
    WHERE clientNo = NEW.clientNo
    AND NEW.dateStart < date(DOB, '+21 years')
)
BEGIN
    SELECT RAISE(ABORT, 'Client must be at least 21 to rent');
END;
""")


# Check age if a client's DOB changes
cursor.executescript("""
CREATE TRIGGER IF NOT EXISTS check_client_dob_update
BEFORE UPDATE OF DOB ON Client
WHEN EXISTS (
    SELECT 1 FROM HireAgreement
    WHERE clientNo = OLD.clientNo
    AND dateStart < date(NEW.DOB, '+21 years')
)
BEGIN
    SELECT RAISE(ABORT, 'Client must be at least 21 to rent');
END;
""")


# Stop vehicles from being rented at the same time
cursor.executescript("""
CREATE TRIGGER IF NOT EXISTS no_overlapping_hires_insert
BEFORE INSERT ON HireAgreement
WHEN EXISTS (
    SELECT 1 FROM HireAgreement
    WHERE regNo = NEW.regNo
    AND NEW.dateStart <= dateReturn
    AND NEW.dateReturn >= dateStart
)
BEGIN
    SELECT RAISE(ABORT, 'Vehicle already rented during these dates');
END;

CREATE TRIGGER IF NOT EXISTS no_overlapping_hires_update
BEFORE UPDATE ON HireAgreement
WHEN EXISTS (
    SELECT 1 FROM HireAgreement
    WHERE regNo = NEW.regNo
    AND hireNo != OLD.hireNo
    AND NEW.dateStart <= dateReturn
    AND NEW.dateReturn >= dateStart
)
BEGIN
    SELECT RAISE(ABORT, 'Vehicle already rented during these dates');
END;
""")


# Save the database
conn.commit()

# Show the tables
print("Database created successfully!")

cursor.execute("""
SELECT name FROM sqlite_master
WHERE type = 'table'
ORDER BY name
""")

print("\nTables in the database:")
for table in cursor.fetchall():
    print(table[0])


# Show the data in each table
tables = ["Outlet", "Vehicle", "Client", "HireAgreement", "Staff"]

for table in tables:
    cursor.execute(f"SELECT * FROM {table}")
    rows = cursor.fetchall()

    print(f"\n{table} contents:")
    for row in rows:
        print(row)


# Check outlets with no vehicles or staff
cursor.execute("""
SELECT Outlet.outletNo
FROM Outlet
LEFT JOIN Vehicle ON Outlet.outletNo = Vehicle.outletNo
LEFT JOIN Staff ON Outlet.outletNo = Staff.outletNo
GROUP BY Outlet.outletNo
HAVING COUNT(DISTINCT Vehicle.regNo) = 0
    OR COUNT(DISTINCT Staff.staffNo) = 0
""")

missing = cursor.fetchall()

if missing:
    print("\nOutlets missing vehicles or staff:")
    for outlet in missing:
        print(outlet[0])
else:
    print("\nAll outlets have vehicles and staff or there are no outlets yet.")


# Close the database
conn.close()
