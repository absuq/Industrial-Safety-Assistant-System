from config import Config


class AnswerGenerator:
    def __init__(self):
        self.backend = Config.GENERATION_BACKEND

    def build_prompt(self, query: str, contexts: list[dict], service_type: str = "simple") -> str:
        if contexts:
            context_block = "\n\n".join(
                [f"[来源:{item['document_title']}]\n{item['text']}" for item in contexts]
            )
        else:
            context_block = "当前未检索到可用知识片段。"

        return (
            "你是一名安全生产知识问答助手，请严格依据提供的参考资料回答。\n"
            "如果资料不足，请明确说明“知识库暂无充分依据”。\n"
            f"问题类型：{service_type}\n"
            f"用户问题：{query}\n\n"
            f"参考资料：\n{context_block}\n\n"
            "请输出简洁、准确、可执行的中文答案。"
        )

    def generate(self, query: str, contexts: list[dict], service_type: str = "simple") -> dict:
        prompt = self.build_prompt(query, contexts, service_type=service_type)
        if not contexts:
            return {
                "answer": "知识库暂无充分依据，建议补充对应制度、作业规程或专家审核意见后再查询。",
                "prompt": prompt,
            }

        bullets = []
        for item in contexts[:3]:
            text = item["text"].replace("\n", " ").strip()
            bullets.append(text[:90])

        answer = (
            f"根据检索到的安全资料，关于“{query}”，可参考以下要点："
            + "；".join(bullets)
            + "。"
        )
        return {"answer": answer, "prompt": prompt}
