"""
Core Feature 3: Eligibility Checker.
Pure functions so they're easy to unit test independently of Flask.
"""


def is_eligible(user, job) -> dict:
    """
    Compare a user's profile against a job's requirements.
    Returns a dict: {"eligible": bool, "reasons": [str, ...]}
    Reasons list is empty when eligible; otherwise explains each failed check.
    """
    reasons = []

    if job.min_cgpa is not None:
        if user.cgpa is None:
            reasons.append("Your profile is missing a CGPA value")
        elif float(user.cgpa) < float(job.min_cgpa):
            reasons.append(
                f"CGPA requirement not met (needs {job.min_cgpa}, you have {user.cgpa})"
            )

    eligible_depts = job.eligible_departments_list()
    if eligible_depts:
        if not user.department:
            reasons.append("Your profile is missing a department")
        elif user.department.strip().upper() not in [d.upper() for d in eligible_depts]:
            reasons.append(
                f"Department not eligible (allowed: {', '.join(eligible_depts)})"
            )

    eligible_years = job.eligible_years_list()
    if eligible_years:
        if user.year is None:
            reasons.append("Your profile is missing a year")
        elif str(user.year) not in eligible_years:
            reasons.append(
                f"Year not eligible (allowed: {', '.join(eligible_years)})"
            )

    return {"eligible": len(reasons) == 0, "reasons": reasons}
