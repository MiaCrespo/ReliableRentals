import sqlite3

# Connect to SQLite
conn = sqlite3.connect("reliable_rentals.db")
cursor = conn.cursor()

# Turn on foreign keys
cursor.execute("PRAGMA foreign_keys = ON")


# Make sure create_database.py has been run first
cursor.execute("""
SELECT COUNT(*) FROM sqlite_master
WHERE type = 'table'
AND name IN ('Outlet', 'Vehicle', 'Client', 'HireAgreement', 'Staff')
""")
if cursor.fetchone()[0] < 5:
    print("Tables not found. Run create_database.py first.")
    conn.close()
    raise SystemExit(1)


# Clear old rows so this script can be run more than once.
# Child tables are cleared before parent tables because of the foreign keys.
for table in ["HireAgreement", "Staff", "Vehicle", "Client", "Outlet"]:
    cursor.execute(f"DELETE FROM {table}")


# Outlet tuples
# (outletNo, street, city, postcode, phoneNo, faxNo)
outlets = [
    (1, "100 Brickell Ave", "Miami", "33131", "3055550101", "3055550102"),
    (2, "250 Ponce de Leon Blvd", "Coral Gables", "33134", "3055550201", "3055550202"),
    (3, "400 E Las Olas Blvd", "Fort Lauderdale", "33301", "9545550301", "9545550302"),
    (4, "75 E Palmetto Park Rd", "Boca Raton", "33432", "5615550401", "5615550402"),
    (5, "900 N Orange Ave", "Orlando", "32801", "4075550501", "4075550502"),
]


# Vehicle tuples
# (regNo, model, make, engineSize, capacity, currentMileage, dailyHireRate, outletNo)
vehicles = [
    ("MIA1001", "Corolla", "Toyota", 1.8, 5, 24500, 45.00, 1),
    ("MIA1002", "Explorer", "Ford", 2.3, 7, 38200, 79.00, 1),
    ("CGB2001", "Civic", "Honda", 2.0, 5, 15300, 49.00, 2),
    ("CGB2002", "Camry", "Toyota", 2.5, 5, 31800, 55.00, 2),
    ("CGB2003", "Tahoe", "Chevrolet", 5.3, 8, 42100, 95.00, 2),
    ("CGB2004", "Transit", "Ford", 3.5, 15, 60400, 120.00, 2),
    ("FTL3001", "Altima", "Nissan", 2.5, 5, 27600, 52.00, 3),
    ("FTL3002", "Wrangler", "Jeep", 3.6, 5, 19900, 85.00, 3),
    ("FTL3003", "Sprinter", "Mercedes-Benz", 2.0, 12, 54300, 135.00, 3),
    ("BOC4001", "Elantra", "Hyundai", 2.0, 5, 12800, 42.00, 4),
    ("BOC4002", "CR-V", "Honda", 1.5, 5, 22400, 62.00, 4),
    ("ORL5001", "Mustang", "Ford", 5.0, 4, 9700, 110.00, 5),
    ("ORL5002", "Odyssey", "Honda", 3.5, 8, 33500, 75.00, 5),
]


# Client tuples
# (clientNo, fName, lName, street, city, postcode, phoneNo, DOB, drivingLicenseNo)
clients = [
    (
        12,
        "Ana",
        "Martinez",
        "1450 SW 8th St",
        "Miami",
        "33135",
        "3055551201",
        "1990-04-12",
        "M635123901120",
    ),
    (
        23,
        "James",
        "Carter",
        "88 NE 2nd Ave",
        "Fort Lauderdale",
        "33301",
        "9545552302",
        "1985-09-30",
        "C636789852300",
    ),
    (
        34,
        "Priya",
        "Patel",
        "2200 Coral Way",
        "Coral Gables",
        "33145",
        "3055553403",
        "1998-01-22",
        "P340456980220",
    ),
    (
        45,
        "Daniel",
        "Kim",
        "510 Glades Rd",
        "Boca Raton",
        "33431",
        "5615554504",
        "2003-06-15",
        "K500321030150",
    ),
    (
        57,
        "Sofia",
        "Rossi",
        "3100 Biscayne Blvd",
        "Miami",
        "33137",
        "3055555705",
        "1979-11-03",
        "R200789790030",
    ),
    (
        68,
        "Marcus",
        "Brown",
        "1200 E Colonial Dr",
        "Orlando",
        "32803",
        "4075556806",
        "1972-02-28",
        "B650412720280",
    ),
]


# Staff tuples
# (staffNo, fName, lName, street, city, postcode, homePhoneNo, DOB, sex,
#  dateJoined, jobTitle, salary, outletNo)
# Each outlet has exactly one Manager, and everyone was 18+ when they joined.
staff = [
    (
        101,
        "Laura",
        "Gomez",
        "620 NW 12th Ave",
        "Miami",
        "33136",
        "3055557101",
        "1980-03-14",
        "F",
        "2012-05-01",
        "Manager",
        68000.00,
        1,
    ),
    (
        102,
        "Kevin",
        "Nguyen",
        "1840 SW 22nd St",
        "Miami",
        "33145",
        "3055557102",
        "1992-07-21",
        "M",
        "2018-03-12",
        "Mechanic",
        46000.00,
        1,
    ),
    (
        103,
        "Jordan",
        "Lee",
        "300 NE 15th St",
        "Miami",
        "33132",
        None,
        "2001-12-05",
        "X",
        "2022-06-20",
        "Clerk",
        34000.00,
        1,
    ),
    (
        201,
        "Robert",
        "Silva",
        "455 Alhambra Cir",
        "Coral Gables",
        "33134",
        "3055557201",
        "1975-08-09",
        "M",
        "2010-02-15",
        "Manager",
        65000.00,
        2,
    ),
    (
        202,
        "Emily",
        "Chen",
        "1220 Sunset Dr",
        "Coral Gables",
        "33143",
        "3055557202",
        "1996-04-27",
        "F",
        "2020-09-01",
        "Assistant",
        39000.00,
        2,
    ),
    (
        203,
        "Carlos",
        "Diaz",
        "980 Red Rd",
        "Coral Gables",
        "33144",
        "3055557203",
        "1988-11-30",
        "M",
        "2015-07-13",
        "Mechanic",
        47500.00,
        2,
    ),
    (
        301,
        "Michelle",
        "Okafor",
        "710 SE 3rd Ave",
        "Fort Lauderdale",
        "33301",
        "9545557301",
        "1983-01-19",
        "F",
        "2014-04-07",
        "Manager",
        66000.00,
        3,
    ),
    (
        302,
        "Tyler",
        "Brooks",
        "2150 N Federal Hwy",
        "Fort Lauderdale",
        "33305",
        "9545557302",
        "2004-02-10",
        "M",
        "2023-01-09",
        "Clerk",
        33500.00,
        3,
    ),
    (
        401,
        "Hannah",
        "Weiss",
        "190 NW 4th Ave",
        "Boca Raton",
        "33432",
        "5615557401",
        "1986-06-02",
        "F",
        "2016-10-17",
        "Manager",
        62000.00,
        4,
    ),
    (
        402,
        "Andre",
        "Thomas",
        "3300 N Military Trl",
        "Boca Raton",
        "33431",
        "5615557402",
        "1999-09-14",
        "M",
        "2021-05-24",
        "Assistant",
        38000.00,
        4,
    ),
    (
        501,
        "David",
        "Park",
        "44 E Central Blvd",
        "Orlando",
        "32801",
        "4075557501",
        "1978-12-22",
        "M",
        "2013-08-05",
        "Manager",
        64000.00,
        5,
    ),
    (
        502,
        "Natalie",
        "Rivera",
        "1615 Edgewater Dr",
        "Orlando",
        "32804",
        "4075557502",
        "1994-03-03",
        "F",
        "2019-11-18",
        "Mechanic",
        45000.00,
        5,
    ),
]


# Hire Agreement tuples
# (hireNo, dateStart, dateReturn, mileageBefore, mileageAfter, clientNo, regNo)
# mileageAfter is NULL for hires that are still open or haven't started yet.
# No vehicle has two hires with overlapping dates, and every client was 21+.
hire_agreements = [
    (1018, "2026-06-01", "2026-06-05", 23800, 24050, 12, "MIA1001"),
    (1019, "2026-08-03", "2026-08-07", 14520, 14890, 34, "CGB2001"),
    (1020, "2026-07-18", "2026-07-25", 19210, 19900, 57, "FTL3002"),
    (1021, "2026-09-10", "2026-09-14", 31120, 31540, 57, "CGB2002"),
    (1022, "2026-10-05", "2026-10-09", 27180, 27600, 23, "FTL3001"),
    (1023, "2026-10-20", "2026-10-23", 22150, 22400, 45, "BOC4002"),
    (1024, "2026-11-02", "2026-11-06", 24050, 24500, 57, "MIA1001"),
    (1025, "2026-12-01", "2026-12-05", 9700, None, 57, "ORL5001"),
    (1026, "2026-12-18", "2026-12-22", 15300, None, 23, "CGB2001"),
    (1027, "2026-12-15", "2026-12-19", 31800, None, 45, "CGB2002"),
    (1028, "2026-12-20", "2026-12-27", 42100, None, 68, "CGB2003"),
]


# Insert the tuples (parents first, then children)
try:
    cursor.executemany("INSERT INTO Outlet VALUES (?, ?, ?, ?, ?, ?)", outlets)
    cursor.executemany("INSERT INTO Vehicle VALUES (?, ?, ?, ?, ?, ?, ?, ?)", vehicles)
    cursor.executemany("INSERT INTO Client VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)", clients)
    cursor.executemany(
        "INSERT INTO Staff VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", staff
    )
    cursor.executemany(
        "INSERT INTO HireAgreement VALUES (?, ?, ?, ?, ?, ?, ?)", hire_agreements
    )
    conn.commit()
    print("Tuples inserted successfully!")
except sqlite3.Error as e:
    conn.rollback()
    print("Error inserting tuples:", e)
    conn.close()
    raise SystemExit(1)


# Print a table with column headers
def print_table(table):
    cursor.execute(f"SELECT * FROM {table}")
    rows = cursor.fetchall()
    headers = [col[0] for col in cursor.description]
    rows_text = [["NULL" if v is None else str(v) for v in row] for row in rows]

    widths = [len(h) for h in headers]
    for row in rows_text:
        for i, value in enumerate(row):
            widths[i] = max(widths[i], len(value))

    print(f"\n{table} ({len(rows)} rows)")
    print(" | ".join(h.ljust(widths[i]) for i, h in enumerate(headers)))
    print("-+-".join("-" * w for w in widths))
    for row in rows_text:
        print(" | ".join(v.ljust(widths[i]) for i, v in enumerate(row)))


# Show the contents of each table
for table in ["Outlet", "Vehicle", "Client", "Staff", "HireAgreement"]:
    print_table(table)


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
    print("\nAll outlets have at least one vehicle and one staff member.")


# Close the database
conn.close()
