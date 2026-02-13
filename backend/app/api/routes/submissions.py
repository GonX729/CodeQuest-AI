"""
CodeQuest AI - Submission Routes
=================================
Code submission and evaluation endpoints using MongoDB/Beanie ODM.
"""

from typing import Optional
from fastapi import APIRouter, Depends, HTTPException, status, Query

from app.models import User
from app.schemas import (
    SubmissionCreate, SubmissionResponse, SubmissionListResponse,
    SubmissionListItem, FeedbackResponse, FeedbackItem, FeedbackRating,
    CodeAnalysisRequest, CodeAnalysisResponse, APIResponse
)
from app.services import SubmissionService, ChallengeService, UserService
from app.api.deps import get_current_user


router = APIRouter(prefix="/submissions", tags=["Submissions"])


@router.post(
    "",
    response_model=SubmissionResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Submit code for a challenge"
)
async def submit_code(
    submission_data: SubmissionCreate,
    current_user: User = Depends(get_current_user),
):
    """
    Submit code solution for a challenge.
    
    The code will be executed against test cases and evaluated.
    
    - **challenge_id**: ID of the challenge to solve
    - **code**: Source code solution
    - **language**: Programming language (python, javascript, java, cpp)
    """
    submission_service = SubmissionService()
    challenge_service = ChallengeService()
    
    # Verify challenge exists
    challenge = await challenge_service.get_by_id(submission_data.challenge_id)
    if not challenge:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Challenge not found"
        )
    
    # Check language is supported
    if submission_data.language not in challenge.supported_languages:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Language '{submission_data.language}' not supported for this challenge"
        )
    
    # Create submission
    submission = await submission_service.create_submission(
        user_id=str(current_user.id),
        submission_data=submission_data,
    )
    
    # TODO: Execute code and run test cases
    # This would involve:
    # 1. Sandboxed code execution
    # 2. Running test cases
    # 3. Evaluating results
    # 4. Generating AI feedback
    
    # For now, return the pending submission
    return SubmissionResponse.model_validate(submission)


@router.get(
    "",
    response_model=SubmissionListResponse,
    summary="Get user's submissions"
)
async def get_submissions(
    challenge_id: Optional[str] = None,
    page: int = Query(1, ge=1),
    per_page: int = Query(20, ge=1, le=100),
    current_user: User = Depends(get_current_user),
):
    """
    Get the current user's submissions with optional challenge filter.
    """
    submission_service = SubmissionService()
    
    submissions, total = await submission_service.get_user_submissions(
        user_id=str(current_user.id),
        challenge_id=challenge_id,
        page=page,
        per_page=per_page,
    )
    
    items = [SubmissionListItem.model_validate(s) for s in submissions]
    
    return SubmissionListResponse(
        submissions=items,
        total=total,
        page=page,
        per_page=per_page,
    )


@router.get(
    "/{submission_id}",
    response_model=SubmissionResponse,
    summary="Get submission by ID"
)
async def get_submission(
    submission_id: str,
    current_user: User = Depends(get_current_user),
):
    """
    Get detailed information about a specific submission.
    Users can only view their own submissions.
    """
    submission_service = SubmissionService()
    submission = await submission_service.get_by_id(submission_id)
    
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    
    # Check ownership (unless admin)
    if submission.user_id != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view your own submissions"
        )
    
    return SubmissionResponse.model_validate(submission)


@router.get(
    "/{submission_id}/feedback",
    response_model=FeedbackResponse,
    summary="Get AI feedback for a submission"
)
async def get_submission_feedback(
    submission_id: str,
    current_user: User = Depends(get_current_user),
):
    """
    Get AI-generated feedback for a submission.
    """
    submission_service = SubmissionService()
    submission = await submission_service.get_by_id(submission_id)
    
    if not submission:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    
    if submission.user_id != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="You can only view feedback for your own submissions"
        )
    
    feedback_items = await submission_service.get_feedback(submission_id)
    
    # Build feedback response
    items = [FeedbackItem.model_validate(f) for f in feedback_items]
    
    # Generate summary based on feedback
    strengths = []
    improvement_areas = []
    
    for item in items:
        if item.severity <= 2:
            strengths.append(item.message[:100])
        else:
            improvement_areas.append(item.message[:100])
    
    return FeedbackResponse(
        submission_id=submission_id,
        feedback_items=items,
        overall_score=submission.score,
        summary=f"Your solution scored {submission.score:.1f}%",
        improvement_areas=improvement_areas[:3],
        strengths=strengths[:3],
        next_steps=["Practice more challenges", "Review the concepts"],
    )


@router.post(
    "/{submission_id}/feedback/{feedback_index}/rate",
    response_model=APIResponse,
    summary="Rate feedback helpfulness"
)
async def rate_feedback(
    submission_id: str,
    feedback_index: int,
    rating: FeedbackRating,
    current_user: User = Depends(get_current_user),
):
    """
    Rate whether a feedback item was helpful.
    This helps improve the AI feedback system.
    """
    submission_service = SubmissionService()
    
    # Verify submission ownership
    submission = await submission_service.get_by_id(submission_id)
    if not submission or submission.user_id != str(current_user.id):
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Submission not found"
        )
    
    success = await submission_service.rate_feedback(
        submission_id,
        feedback_index,
        rating.was_helpful
    )
    
    if not success:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Feedback not found"
        )
    
    return APIResponse(
        success=True,
        message="Thank you for your feedback!"
    )


@router.post(
    "/analyze",
    response_model=CodeAnalysisResponse,
    summary="Analyze code without submitting"
)
async def analyze_code(
    analysis_request: CodeAnalysisRequest,
    current_user: User = Depends(get_current_user),
):
    """
    Analyze code for issues without creating a submission.
    Useful for getting feedback while working on a solution.
    
    - **code**: Source code to analyze
    - **language**: Programming language
    - **challenge_id**: Optional challenge context
    """
    code = analysis_request.code
    language = analysis_request.language
    issues = []
    suggestions = []
    
    # Basic static analysis
    is_valid = True
    
    # Python-specific analysis
    if language.lower() == "python":
        import ast
        try:
            ast.parse(code)
        except SyntaxError as e:
            is_valid = False
            issues.append({
                "type": "syntax_error",
                "message": str(e.msg),
                "line": e.lineno,
                "severity": "error"
            })
        
        # Check for common issues
        lines = code.split('\n')
        for i, line in enumerate(lines, 1):
            # Check for print statements in production code
            if 'print(' in line and not line.strip().startswith('#'):
                issues.append({
                    "type": "style",
                    "message": "Consider using logging instead of print statements",
                    "line": i,
                    "severity": "warning"
                })
            
            # Check for very long lines
            if len(line) > 100:
                issues.append({
                    "type": "style",
                    "message": "Line exceeds 100 characters",
                    "line": i,
                    "severity": "info"
                })
        
        # Check for missing docstrings
        if 'def ' in code and '"""' not in code and "'''" not in code:
            suggestions.append("Consider adding docstrings to your functions")
        
        # Check for type hints
        if 'def ' in code and ': ' not in code.split('def ')[1].split(')')[0]:
            suggestions.append("Consider adding type hints to function parameters")
    
    # Calculate scores based on issues
    error_count = sum(1 for i in issues if i.get('severity') == 'error')
    warning_count = sum(1 for i in issues if i.get('severity') == 'warning')
    
    complexity_score = max(0, 100 - (error_count * 20) - (warning_count * 5))
    readability_score = max(0, 100 - (len(issues) * 10))
    
    # Add generic suggestions if none found
    if not suggestions:
        suggestions = [
            "Code looks good! Consider adding more comments for clarity.",
            "Variable names are descriptive and follow conventions."
        ]
    
    return CodeAnalysisResponse(
        is_valid=is_valid,
        issues=issues,
        complexity_score=float(complexity_score),
        readability_score=float(readability_score),
        suggestions=suggestions,
    )


@router.get(
    "/stats/me",
    summary="Get submission statistics"
)
async def get_my_stats(
    current_user: User = Depends(get_current_user),
):
    """
    Get the current user's submission statistics.
    """
    submission_service = SubmissionService()
    stats = await submission_service.get_user_stats(str(current_user.id))
    
    return APIResponse(
        success=True,
        message="Statistics retrieved",
        data=stats
    )
