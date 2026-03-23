class QueryRouter:
    def __init__(self):
        self.high_frequency_map = {
            "动火作业前需要做哪些准备": "动火作业前应完成作业审批、清理周边可燃物、配置灭火器材，并确认气体检测合格。",
            "受限空间作业原则是什么": "受限空间作业应遵循先通风、再检测、后作业的基本原则。",
        }

    def route(self, query: str) -> dict:
        normalized = query.strip().rstrip("？?。.")
        if normalized in self.high_frequency_map:
            return {
                "route": "high_frequency",
                "cached_answer": self.high_frequency_map[normalized],
            }

        service_keywords = ["作业", "安全", "规范", "审批", "制度", "检测", "应急", "风险"]
        if any(keyword in normalized for keyword in service_keywords):
            return {
                "route": "service",
                "intent": "safety_knowledge",
                "service_type": self._classify_service_query(normalized),
            }

        return {"route": "general", "intent": "general_knowledge"}

    def _classify_service_query(self, query: str) -> str:
        if any(keyword in query for keyword in ["如果", "假如", "假设", "若"]):
            return "hypothetical"
        if any(keyword in query for keyword in ["步骤", "流程", "分别", "有哪些", "怎么做"]):
            return "sub_query"
        if any(keyword in query for keyword in ["原因", "追溯", "为什么", "依据"]):
            return "traceback"
        return "simple"
