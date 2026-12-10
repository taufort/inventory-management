// CSV export helpers (RFC 4180 style, comma separated, CRLF line endings)

// Characters that make spreadsheet apps (Excel, LibreOffice, Sheets) treat a
// cell as a formula. Prefixing with a quote neutralises CSV/formula injection.
const FORMULA_PREFIXES = ['=', '+', '-', '@', '\t', '\r']

export function escapeCsvCell(value) {
  if (value === null || value === undefined) return ''
  // Numbers are written as-is so spreadsheets keep them numeric
  // (a negative number would otherwise be caught by the '-' formula guard).
  if (typeof value === 'number') return Number.isFinite(value) ? String(value) : ''
  let text = String(value)
  if (FORMULA_PREFIXES.includes(text[0])) text = `'${text}`
  if (/[",\r\n]/.test(text)) text = `"${text.replace(/"/g, '""')}"`
  return text
}

export function toCsv(headers, rows) {
  return [headers, ...rows].map(row => row.map(escapeCsvCell).join(',')).join('\r\n')
}

export function downloadCsv(filename, csv) {
  // The BOM lets Excel detect UTF-8 (needed for the Japanese headers).
  const blob = new Blob(['﻿' + csv], { type: 'text/csv;charset=utf-8' })
  const url = URL.createObjectURL(blob)
  const link = document.createElement('a')
  link.href = url
  link.download = filename
  document.body.appendChild(link)
  link.click()
  link.remove()
  URL.revokeObjectURL(url)
}
