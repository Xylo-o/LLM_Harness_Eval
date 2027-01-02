from datetime import datetime
from sqlalchemy import select
from sqlalchemy.orm import Session
from harness.db import Run, TestCase, Result, Score, engine

def save_run(suite_name, model_name, model_version, results):
    with Session(engine) as session:
        run = Run(suite_name=suite_name, model_name=model_name, model_version=model_version,)
        session.add(run)
        session.flush()

        for case_result in results:
            stmt = select(TestCase).where(
                TestCase.suite_name == suite_name,
                TestCase.case_key == case_result.case_key,
            )
            test_case = session.scalars(stmt).first()

            if test_case is None:
                test_case = TestCase(
                    suite_name=suite_name,
                    case_key=case_result.case_key,
                    prompt=case_result.prompt,
                    case_metadata={},
                    scorer_config=case_result.scorer_config,
                )
                session.add(test_case)
                session.flush()
            result = Result(
                run_id=run.id,
                test_case_id=test_case.id,
                raw_response=case_result.response,
                latency_ms=case_result.latency_ms,
                tokens_in=case_result.tokens_in,
                tokens_out=case_result.tokens_out,
                error=case_result.error,
            )
            session.add(result)
            session.flush()
            for score_result in case_result.scores:
                score = Score(
                    result_id=result.id,
                    scorer_name=score_result.scorer_name,
                    passed=score_result.passed,
                    detail=score_result.detail,
                )
                session.add(score)
        run.finished_at = datetime.now()
        session.commit()
        return run.id
