import pytest
from pydantic import ValidationError

from module_rag.entity.vo.rag_vo import RetrievalReq


@pytest.mark.parametrize('top_k', [1, 5, 100])
def test_retrieval_top_k_accepts_supported_range(top_k: int) -> None:
    req = RetrievalReq(query='sales', dataset_ids=['dataset-1'], top_k=top_k)
    assert req.top_k == top_k


@pytest.mark.parametrize('top_k', [0, -1, 101, 1000])
def test_retrieval_top_k_rejects_out_of_range(top_k: int) -> None:
    with pytest.raises(ValidationError):
        RetrievalReq(query='sales', dataset_ids=['dataset-1'], top_k=top_k)


def test_retrieval_top_k_keeps_default_and_camel_case_alias() -> None:
    assert RetrievalReq(query='sales', dataset_ids=['dataset-1']).top_k == 5
    assert RetrievalReq.model_validate(
        {'query': 'sales', 'datasetIds': ['dataset-1'], 'topK': 20}
    ).top_k == 20
