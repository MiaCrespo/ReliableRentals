import sqlite3

# Connect to Reliable Rentals database
conn = sqlite3.connect("reliable_rentals.db")
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON")


# Run a query (with optional parameters) and print the results as a table
def run_query(title, sql, params=()):
    print("\n" + "=" * 75)
    print(title)
    print("=" * 75)

    cursor.execute(sql, params)

    columns = [description[0] for description in cursor.description]
    results = cursor.fetchall()
    rows_text = [
        ["NULL" if value is None else str(value) for value in row]
        for row in results
    ]

    widths = [len(c) for c in columns]
    for row in rows_text:
        for i, value in enumerate(row):
            widths[i] = max(widths[i], len(value))

    print(" | ".join(c.ljust(widths[i]) for i, c in enumerate(columns)))
    print("-+-".join("-" * w for w in widths))

    if rows_text:
        for row in rows_text:
            print(" | ".join(v.ljust(widths[i]) for i, v in enumerate(row)))
    else:
        print("No records found.")

    print("Total records:", len(results))


# Query 1 (Transaction 1)
# List all vehicles at outlet 3, with the outlet's address and phone number.
run_query(
    "QUERY 1: Vehicles at Outlet 3 with the Outlet's Address and Phone",
    """
    SELECT O.outletNo, O.street, O.city, O.postcode, O.phoneNo,
           V.regNo, V.make, V.model, V.dailyHireRate
    FROM Outlet O
    INNER JOIN Vehicle V
        ON O.outletNo = V.outletNo
    WHERE O.outletNo = ?
    ORDER BY V.regNo
    """,
    (3,)
)


# Query 2 (Transaction 2)
# Full details of hire agreement 1024, including the client's name and phone
# number, the vehicle's make and model, and the total hire charge.
# Total charge = number of days between dateStart and dateReturn * dailyHireRate
run_query(
    "QUERY 2: Full Details of Hire Agreement 1024 with Total Charge",
    """
    SELECT H.hireNo, C.clientNo, C.fName, C.lName, C.phoneNo,
           V.regNo, V.make, V.model,
           H.dateStart, H.dateReturn,
           CAST(julianday(H.dateReturn) - julianday(H.dateStart)
                AS INTEGER) AS hireDays,
           V.dailyHireRate,
           CAST(julianday(H.dateReturn) - julianday(H.dateStart)
                AS INTEGER) * V.dailyHireRate AS totalCharge
    FROM HireAgreement H
    INNER JOIN Client C
        ON H.clientNo = C.clientNo
    INNER JOIN Vehicle V
        ON H.regNo = V.regNo
    WHERE H.hireNo = ?
    """,
    (1024,)
)


# Query 3 (Transaction 3)
# List all hire agreements made by client 57, showing the vehicle's make and
# model and the miles driven on each hire.
# milesDriven is NULL when the vehicle has not been returned yet.
run_query(
    "QUERY 3: Hire Agreements Made by Client 57 with Miles Driven",
    """
    SELECT C.clientNo, C.fName, C.lName,
           H.hireNo, H.dateStart, H.dateReturn,
           V.regNo, V.make, V.model,
           H.mileageBefore, H.mileageAfter,
           H.mileageAfter - H.mileageBefore AS milesDriven
    FROM Client C
    INNER JOIN HireAgreement H
        ON C.clientNo = H.clientNo
    INNER JOIN Vehicle V
        ON H.regNo = V.regNo
    WHERE C.clientNo = ?
    ORDER BY H.dateStart
    """,
    (57,)
)


# Query 4 (Transaction 4)
# Which vehicles at outlet 2 are available to hire on the 20th of December 2026?
# A vehicle is available if it has no hire agreement where the date falls
# between dateStart and dateReturn.
run_query(
    "QUERY 4: Vehicles at Outlet 2 Available on 2026-12-20",
    """
    SELECT V.regNo, V.make, V.model, V.capacity, V.dailyHireRate,
           V.outletNo
    FROM Vehicle V
    WHERE V.outletNo = ?
    AND NOT EXISTS (
        SELECT 1
        FROM HireAgreement H
        WHERE H.regNo = V.regNo
        AND ? BETWEEN H.dateStart AND H.dateReturn
    )
    ORDER BY V.regNo
    """,
    (2, "2026-12-20")
)


# Query 5 (Transaction 5)
# List the staff at each outlet with their job title and salary, and the
# total salary cost of each outlet.
run_query(
    "QUERY 5: Staff at Each Outlet with Salary and Outlet Total Salary Cost",
    """
    SELECT O.outletNo, O.city,
           S.staffNo, S.fName, S.lName, S.jobTitle, S.salary,
           SUM(S.salary) OVER (PARTITION BY O.outletNo) AS outletTotalSalary
    FROM Outlet O
    INNER JOIN Staff S
        ON O.outletNo = S.outletNo
    ORDER BY O.outletNo, S.staffNo
    """
)


conn.close()

print("\nAll five SQL queries executed successfully.")
