// ai-interview-coach/frontend/src/components/coding/CodeEditor.tsx
// Monaco Editor wrapper with language switching, theme, and keyboard shortcuts.
import { useRef, useCallback } from 'react'
import Editor, { OnMount, OnChange } from '@monaco-editor/react'
import type { editor } from 'monaco-editor'
import { cn } from '@/utils/cn'

export interface CodeEditorProps {
  value: string
  onChange: (value: string) => void
  language?: string
  readOnly?: boolean
  height?: string
  className?: string
  onRun?: () => void   // triggered by Ctrl+Enter / Cmd+Enter
}

const MONACO_THEME = 'vs-dark'

// Map our language IDs to Monaco language IDs
const MONACO_LANG_MAP: Record<string, string> = {
  python: 'python',
  javascript: 'javascript',
  typescript: 'typescript',
  java: 'java',
  cpp: 'cpp',
  c: 'c',
  go: 'go',
  rust: 'rust',
  csharp: 'csharp',
  kotlin: 'kotlin',
  bash: 'shell',
  php: 'php',
  ruby: 'ruby',
  r: 'r',
  sql: 'sql',
}

export default function CodeEditor({
  value,
  onChange,
  language = 'python',
  readOnly = false,
  height = '400px',
  className,
  onRun,
}: CodeEditorProps) {
  const editorRef = useRef<editor.IStandaloneCodeEditor | null>(null)

  const handleMount: OnMount = useCallback(
    (editorInstance, monaco) => {
      editorRef.current = editorInstance

      // Ctrl+Enter / Cmd+Enter → run code
      editorInstance.addCommand(
        monaco.KeyMod.CtrlCmd | monaco.KeyCode.Enter,
        () => onRun?.(),
      )

      // Sensible defaults
      editorInstance.updateOptions({
        fontSize: 14,
        fontFamily: '"JetBrains Mono", "Fira Code", monospace',
        fontLigatures: true,
        minimap: { enabled: false },
        scrollBeyondLastLine: false,
        wordWrap: 'on',
        lineNumbers: 'on',
        glyphMargin: false,
        folding: true,
        automaticLayout: true,
        tabSize: 4,
        insertSpaces: true,
        suggestOnTriggerCharacters: true,
        quickSuggestions: true,
        readOnly,
      })
    },
    [onRun, readOnly],
  )

  const handleChange: OnChange = useCallback(
    (val) => onChange(val ?? ''),
    [onChange],
  )

  return (
    <div className={cn('overflow-hidden rounded-xl border border-border', className)}>
      {/* Editor toolbar */}
      <div className="flex items-center px-4 py-2 bg-[#1e1e1e] border-b border-white/10">
        <div className="flex gap-1.5">
          <span className="w-3 h-3 rounded-full bg-red-500/70" />
          <span className="w-3 h-3 rounded-full bg-yellow-500/70" />
          <span className="w-3 h-3 rounded-full bg-green-500/70" />
        </div>
        <span className="ml-4 text-xs text-white/40 font-mono">
          {language} {readOnly ? '(read only)' : '— Ctrl+Enter to run'}
        </span>
      </div>

      <Editor
        height={height}
        language={MONACO_LANG_MAP[language] ?? language}
        value={value}
        theme={MONACO_THEME}
        onMount={handleMount}
        onChange={handleChange}
        loading={
          <div className="h-full flex items-center justify-center bg-[#1e1e1e] text-white/40 text-sm">
            Loading editor…
          </div>
        }
        options={{
          readOnly,
          fontSize: 14,
          minimap: { enabled: false },
          scrollBeyondLastLine: false,
          wordWrap: 'on',
          automaticLayout: true,
        }}
      />
    </div>
  )
}
