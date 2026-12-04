
import sqlite3

# Connect to Reliable Rentals database
conn = sqlite3.connect("reliable_rentals.db")
cursor = conn.cursor()

cursor.execute("PRAGMA foreign_keys = ON")


def run_query(title, sql):
    print("\n" + "=" * 75)
    print(title)
    print("=" * 75)

    cursor.execute(sql)

    columns = [description[0] for description in cursor.description]

    print(" | ".join(columns))
    print("-" * 75)

    results = cursor.fetchall()

    if results:
        for row in results:
            print(" | ".join(
                "NULL" if value is None else str(value)
                for value in row
            ))
    else:
        print("No records found.")

    print("Total records:", len(results))


# Query 1
run_query(
    "QUERY 1: Vehicles Assigned to Each Outlet",
    """
    SELECT V.regNo, V.make, V.model,
           V.dailyHireRate, O.outletNo,
           O.street, O.city, O.postcode
    FROM Vehicle V
    INNER JOIN Outlet O
        ON V.outletNo = O.outletNo
    ORDER BY O.outletNo, V.regNo
    """
)


# Query 2
run_query(
    "QUERY 2: Client Hire Agreement Information",
    """
    SELECT C.clientNo, C.fName, C.lName,
           C.phoneNo, H.hireNo,
           V.regNo, V.make, V.model,
           H.dateStart, H.dateReturn
    FROM Client C
    INNER JOIN HireAgreement H
        ON C.clientNo = H.clientNo
    INNER JOIN Vehicle V
        ON H.regNo = V.regNo
    ORDER BY C.clientNo
    """
)


# Query 3
run_query(
    "QUERY 3: Staff Information by Outlet",
    """
    SELECT S.staffNo, S.fName, S.lName,
           S.jobTitle, S.salary,
           O.outletNo, O.city, O.street
    FROM Staff S
    INNER JOIN Outlet O
        ON S.outletNo = O.outletNo
    ORDER BY O.outletNo, S.staffNo
    """
)


# Query 4
run_query(
    "QUERY 4: Total Hires Per Vehicle",
    """
    SELECT V.regNo, V.make, V.model,
           COUNT(H.hireNo) AS totalHires
    FROM Vehicle V
    LEFT JOIN HireAgreement H
        ON V.regNo = H.regNo
    GROUP BY V.regNo, V.make, V.model
    ORDER BY totalHires DESC
    """
)


# Query 5
run_query(
    "QUERY 5: Estimated Rental Charges",
    """
    SELECT C.clientNo, C.fName, C.lName,
           H.hireNo, V.regNo,
           V.make, V.model,
           V.dailyHireRate,
           CAST(
               julianday(H.dateReturn) -
               julianday(H.dateStart)
               AS INTEGER
           ) AS rentalDays,
           V.dailyHireRate *
           CAST(
               julianday(H.dateReturn) -
               julianday(H.dateStart)
               AS INTEGER
           ) AS estimatedCharge
    FROM HireAgreement H
    INNER JOIN Client C
        ON H.clientNo = C.clientNo
    INNER JOIN Vehicle V
        ON H.regNo = V.regNo
    ORDER BY H.hireNo
    """
)


conn.close()

print("\nAll five SQL queries executed successfully.")
