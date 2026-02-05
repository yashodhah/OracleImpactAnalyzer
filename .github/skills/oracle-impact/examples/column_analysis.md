# Example: Column Impact Analysis

## Command
```bash
oracle-impact analyze-column EMPLOYEES PHONE --change-type rename
```

## Sample Output

# Column Impact Analysis: EMPLOYEES.PHONE

**Proposed Change:** RENAME
**Generated:** 2026-02-04 10:35:00

---

## Summary

| Metric | Value |
|--------|-------|
| **Risk Level** | MEDIUM |
| **Risk Score** | 35/100 |
| **Source References** | 8 |
| **Constraints Affected** | 1 |
| **Indexes Affected** | 0 |

## Source Code References

### GET_EMPLOYEE_CONTACT (PROCEDURE)
```sql
Line 15: SELECT PHONE, EMAIL FROM EMPLOYEES WHERE EMPLOYEE_ID = p_emp_id;
Line 28: v_phone := emp_rec.PHONE;
```

### UPDATE_EMPLOYEE_PKG (PACKAGE BODY)
```sql
Line 142: UPDATE EMPLOYEES SET PHONE = p_new_phone WHERE EMPLOYEE_ID = p_emp_id;
Line 156: IF p_phone IS NOT NULL THEN
```

### EMPLOYEE_DIRECTORY_VW (VIEW)
```sql
Line 5: e.PHONE AS contact_phone,
```

### HR_REPORTS_PKG (PACKAGE BODY)
```sql
Line 234: NVL(PHONE, 'N/A') as phone_number
Line 267: WHERE PHONE IS NOT NULL
```

## Affected Constraints

| Constraint | Type | Status |
|------------|------|--------|
| `CHK_PHONE_FORMAT` | C | ENABLED |

## Affected Indexes

No indexes include this column.

## Recommendations

- Update all source code references before renaming
- Consider using a synonym during transition period
- Test thoroughly in non-production environment first
- Review all dependent objects for compatibility

## Testing Checklist

- [ ] Test GET_EMPLOYEE_CONTACT functionality after change
- [ ] Test UPDATE_EMPLOYEE_PKG functionality after change
- [ ] Test EMPLOYEE_DIRECTORY_VW functionality after change
- [ ] Test HR_REPORTS_PKG functionality after change

---

# Example: Adding a Column (Low Impact)

## Command
```bash
oracle-impact analyze-column EMPLOYEES EMAIL --change-type add
```

## Sample Output

# Column Impact Analysis: EMPLOYEES.EMAIL

**Proposed Change:** ADD
**Generated:** 2026-02-04 10:40:00

---

## Summary

| Metric | Value |
|--------|-------|
| **Risk Level** | LOW |
| **Risk Score** | 5/100 |
| **Source References** | 0 |
| **Constraints Affected** | 0 |
| **Indexes Affected** | 0 |

## Source Code References

No existing references found (column does not exist yet).

## Recommendations

- Consider adding NOT NULL constraint after backfilling data
- Update relevant INSERT statements if needed
- Low risk change - standard deployment process recommended

## Testing Checklist

- [ ] Basic smoke testing recommended
