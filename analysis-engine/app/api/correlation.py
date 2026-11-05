from fastapi import APIRouter
from typing import Dict, List, Set, Any

from app.schemas.correlation import (
    CorrelationRequest,
    CorrelationResult,
    CorrelationMatch,
    GraphNode,
    GraphLink,
    IndicatorItem
)

router = APIRouter(prefix="/correlate", tags=["Evidence Correlation"])

MANDATORY_DISCLAIMER = (
    "CORRELATION DOES NOT PROVE CAUSATION: A shared IP address, domain, username or timestamp "
    "is an investigative lead, not conclusive proof of attribution, common intent, or compromise. "
    "Shared infrastructure may stem from multi-tenant cloud hosting, CDN distribution, or proxy nodes."
)

@router.post("", response_model=CorrelationResult)
def correlate_indicators(request: CorrelationRequest):
    # Group indicators by (type, value)
    grouped: Dict[tuple[str, str], Dict[str, Any]] = {}
    
    for item in request.indicators:
        val = item.indicator_value.strip().lower()
        if not val:
            continue
        key = (item.indicator_type.lower(), val)
        if key not in grouped:
            grouped[key] = {
                "type": item.indicator_type,
                "value": item.indicator_value.strip(),
                "evidence_ids": set(),
                "evidence_names": set(),
                "contexts": []
            }
        grouped[key]["evidence_ids"].add(item.evidence_id)
        grouped[key]["evidence_names"].add(item.evidence_name)
        if item.context:
            grouped[key]["contexts"].append(item.context)

    matches: List[CorrelationMatch] = []
    nodes_dict: Dict[str, GraphNode] = {}
    links: List[GraphLink] = []

    for (itype, _), data in grouped.items():
        val = data["value"]
        ev_ids = sorted(list(data["evidence_ids"]))
        ev_names = sorted(list(data["evidence_names"]))
        
        # We consider it a correlation if it links 2 or more distinct evidence items,
        # or if an explicit critical indicator appears
        if len(ev_ids) >= 2:
            sev = "HIGH" if itype in ["hash", "domain"] else "MEDIUM"
            explanation = (
                f"Indicator '{val}' ({itype.upper()}) was independently identified in {len(ev_ids)} "
                f"separate evidence item(s): {', '.join(ev_names)}. This establishes a common pivot point for inquiry."
            )
            matches.append(CorrelationMatch(
                indicator_type=itype,
                indicator_value=val,
                matched_evidence_ids=ev_ids,
                matched_evidence_names=ev_names,
                occurrences_count=len(ev_ids),
                severity=sev,
                explanation=explanation
            ))

            # Add indicator node
            node_id = f"ind_{itype}_{val}"
            if node_id not in nodes_dict:
                nodes_dict[node_id] = GraphNode(
                    id=node_id,
                    label=val,
                    type=itype
                )

            # Add evidence nodes and links
            for i, eid in enumerate(ev_ids):
                ename = ev_names[i] if i < len(ev_names) else eid
                if eid not in nodes_dict:
                    nodes_dict[eid] = GraphNode(
                        id=eid,
                        label=ename,
                        type="evidence",
                        evidence_id=eid
                    )
                links.append(GraphLink(
                    source=eid,
                    target=node_id,
                    relationship=f"Contains {itype.upper()}"
                ))

    summary = (
        f"Processed {len(request.indicators)} indicator record(s). "
        f"Discovered {len(matches)} multi-source correlation match(es) spanning "
        f"{len([n for n in nodes_dict.values() if n.type == 'evidence'])} linked evidence item(s)."
    )

    return CorrelationResult(
        total_indicators=len(request.indicators),
        correlations_found=len(matches),
        matches=matches,
        nodes=list(nodes_dict.values()),
        links=links,
        disclaimer=MANDATORY_DISCLAIMER,
        summary=summary
    )
