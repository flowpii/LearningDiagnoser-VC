// 轻量 Markdown 行内渲染（先转义 HTML，再支持 **加粗**、*斜体*、`行内代码`）。
// 用于 AI 助手回复与渐构段落内容；容器需保留 white-space: pre-wrap 以维持换行。

function escapeHtml(text: string): string {
  return text
    .replace(/&/g, '&amp;')
    .replace(/</g, '&lt;')
    .replace(/>/g, '&gt;')
    .replace(/"/g, '&quot;')
    .replace(/'/g, '&#39;')
}

export function renderMarkdown(text: string | null | undefined): string {
  if (!text) return ''
  let html = escapeHtml(String(text))
  // 行内代码先占位，避免代码内部的 * 被当作强调
  const codes: string[] = []
  html = html.replace(/`([^`\n]+)`/g, (_m, code: string) => {
    codes.push(code)
    return `\u0000CODE${codes.length - 1}\u0000`
  })
  html = html.replace(/\*\*([^*\n]+)\*\*/g, '<strong>$1</strong>')
  html = html.replace(/(^|[^*])\*([^*\n]+)\*/g, '$1<em>$2</em>')
  html = html.replace(/\u0000CODE(\d+)\u0000/g, (_m, i: string) => `<code>${codes[Number(i)]}</code>`)
  return html
}
