

#include <iostream>
#include <string>
using namespace std;

class Employee {
private:
    string employee_name;
    int employee_id;
    string designation;
    double salary;

public:
    // Default Constructor
    Employee() {
        employee_name = "Unknown";
        employee_id = 0;
        designation = "None";
        salary = 0.0;
    }

    // Overloaded Constructor
    Employee(string name, int id, string desig, double sal) {
        employee_name = name;
        employee_id = id;
        designation = desig;
        salary = sal;
    }

    // Setters
    void setEmployeeName(string name) {
        employee_name = name;
    }

    void setEmployeeId(int id) {
        employee_id = id;
    }

    void setDesignation(string desig) {
        designation = desig;
    }

    void setSalary(double sal) {
        salary = sal;
    }

    // Getters
    string getEmployeeName() const {
        return employee_name;
    }

    int getEmployeeId() const {
        return employee_id;
    }

    string getDesignation() const {
        return designation;
    }

    double getSalary() const {
        return salary;
    }

    // Required Member Functions
    void checkSalary() const {
        cout << employee_name << " (ID: " << employee_id << ") checked salary: " << salary << endl;
    }

    void requestSystem() const {
        cout << "IT Request: " << employee_name << " (ID: " << employee_id 
             << ", " << designation << ") has requested a system from IT." << endl;
    }

    // Print Function
    void print() const {
        cout << "\n--- Employee Details ---" << endl;
        cout << "Name:        " << employee_name << endl;
        cout << "ID:          " << employee_id << endl;
        cout << "Designation: " << designation << endl;
        cout << "Salary:      " << salary << endl;
        cout << "------------------------\n" << endl;
    }
};

int main() {
    // 1. Testing Default Constructor & Setters
    Employee emp1;
    emp1.setEmployeeName("Hassan");
    emp1.setEmployeeId(456);
    emp1.setDesignation("Software Engineer");
    emp1.setSalary(85000.0);

    emp1.print();
    emp1.checkSalary();
    emp1.requestSystem();

    // 2. Testing Overloaded Constructor & Getters
    Employee emp2("Danish", 102, "Project Manager", 120000.0);

    cout << "\nTesting Getters on emp2:" << endl;
    cout << "Name:        " << emp2.getEmployeeName() << endl;
    cout << "Designation: " << emp2.getDesignation() << endl;

    emp2.print();
    emp2.checkSalary();
    emp2.requestSystem();

    return 0;
}