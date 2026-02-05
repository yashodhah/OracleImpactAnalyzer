# Example: Table Impact Analysis

## Command
```bash
oracle-impact analyze-table EMPLOYEES --schema HR
```

## Sample Output

# Impact Analysis: HR.EMPLOYEES

**Generated:** 2026-02-04 10:30:00

---

## Summary

| Metric | Value |
|--------|-------|
| **Risk Level** | HIGH |
| **Risk Score** | 67/100 |
| **Direct Dependencies** | 12 |
| **Triggers** | 3 |
| **Foreign Key References** | 5 |
| **Dependent Views** | 4 |

## Risk Factors

### HIGH: Direct Dependencies

12 objects directly depend on this table

**Affected Objects:**
- `GET_EMPLOYEE_DETAILS`
- `UPDATE_SALARY_PKG`
- `EMPLOYEE_VALIDATION_PKG`
- `HR_REPORTS_PKG`
- `CALCULATE_BONUS`
- ... and 7 more

### HIGH: Foreign Key References

5 tables have foreign keys to this table

**Affected Objects:**
- `DEPARTMENTS`
- `JOB_HISTORY`
- `PAYROLL`
- `BENEFITS`
- `TRAINING_RECORDS`

### MEDIUM: Triggers

3 triggers will be affected

**Affected Objects:**
- `EMPLOYEE_AUDIT_TRG`
- `EMPLOYEE_SALARY_TRG`
- `EMPLOYEE_STATUS_TRG`

## Dependencies

| Object Name | Type | Status | Last Modified |
|-------------|------|--------|---------------|
| `GET_EMPLOYEE_DETAILS` | FUNCTION | VALID | 2026-01-15 |
| `UPDATE_SALARY_PKG` | PACKAGE BODY | VALID | 2026-01-20 |
| `EMPLOYEE_VALIDATION_PKG` | PACKAGE BODY | VALID | 2026-01-10 |
| `HR_REPORTS_PKG` | PACKAGE BODY | VALID | 2025-12-01 |
| `CALCULATE_BONUS` | PROCEDURE | VALID | 2025-11-15 |

## Triggers

| Trigger Name | Type | Event | Status |
|--------------|------|-------|--------|
| `EMPLOYEE_AUDIT_TRG` | AFTER EACH ROW | INSERT OR UPDATE OR DELETE | ENABLED |
| `EMPLOYEE_SALARY_TRG` | BEFORE EACH ROW | UPDATE | ENABLED |
| `EMPLOYEE_STATUS_TRG` | AFTER EACH ROW | UPDATE | ENABLED |

## Foreign Key References

Tables with foreign keys pointing to this table:

| Referencing Table | Constraint | Column |
|-------------------|------------|--------|
| `DEPARTMENTS` | FK_DEPT_MGR | MANAGER_ID |
| `JOB_HISTORY` | FK_JOB_HIST_EMP | EMPLOYEE_ID |
| `PAYROLL` | FK_PAYROLL_EMP | EMPLOYEE_ID |
| `BENEFITS` | FK_BENEFITS_EMP | EMPLOYEE_ID |
| `TRAINING_RECORDS` | FK_TRAINING_EMP | EMPLOYEE_ID |

## Dependent Views

- `EMPLOYEE_DIRECTORY_VW` (Status: VALID)
- `EMPLOYEE_SUMMARY_VW` (Status: VALID)
- `DEPARTMENT_ROSTER_VW` (Status: VALID)
- `PAYROLL_SUMMARY_VW` (Status: VALID)

## Recommendations

1. Schedule change during maintenance window
2. Create comprehensive rollback plan before proceeding
3. Notify all dependent application teams
4. Test thoroughly in non-production environment first
5. Review all dependent objects for compatibility
6. Coordinate with teams owning: DEPARTMENTS, JOB_HISTORY, PAYROLL, BENEFITS, TRAINING_RECORDS
7. Review trigger logic for compatibility with change

## Testing Checklist

- [ ] Test GET_EMPLOYEE_DETAILS functionality after change
- [ ] Test UPDATE_SALARY_PKG functionality after change
- [ ] Test EMPLOYEE_VALIDATION_PKG functionality after change
- [ ] Test HR_REPORTS_PKG functionality after change
- [ ] Test CALCULATE_BONUS functionality after change
- [ ] Test EMPLOYEE_AUDIT_TRG functionality after change
- [ ] Test EMPLOYEE_SALARY_TRG functionality after change
- [ ] Test EMPLOYEE_STATUS_TRG functionality after change
