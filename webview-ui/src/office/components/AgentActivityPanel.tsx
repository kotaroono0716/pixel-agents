import { useEffect, useState } from 'react';

import { NOBORDER_AGENT_LABEL_FALLBACK_COLOR } from '../../constants.js';
import type { OfficeState } from '../engine/officeState.js';
import { getActivityText } from '../toolUtils.js';
import type { ToolActivity } from '../types.js';

interface AgentActivityPanelProps {
  officeState: OfficeState;
  agents: number[];
  agentTools: Record<number, ToolActivity[]>;
  agentNames: Record<string, string>;
  agentColors: Record<string, string>;
}

/**
 * NoBorder: 画面右に「誰が今なにをしているか」の作業ログを縦に並べるパネル。
 * オフィス内のキャラは名前だけ、作業内容はここに集約する。
 */
export function AgentActivityPanel({
  officeState,
  agents,
  agentTools,
  agentNames,
  agentColors,
}: AgentActivityPanelProps) {
  // 状態(idle/active)を定期的に反映するための再描画ティック
  const [, setTick] = useState(0);
  useEffect(() => {
    const t = setInterval(() => setTick((n) => n + 1), 700);
    return () => clearInterval(t);
  }, []);

  const rows = agents
    .map((id) => {
      const ch = officeState.characters.get(id);
      if (!ch || ch.isSubagent) return null;
      const folder = ch.folderName ?? '';
      const name = agentNames[folder] || folder || `Agent ${id}`;
      const color = agentColors[folder];
      const activity = getActivityText(id, agentTools, ch.isActive);
      const isIdle = activity === 'Idle';
      return { id, name, color, activity: isIdle ? '待機中' : activity, isIdle };
    })
    .filter((r): r is NonNullable<typeof r> => r !== null);

  if (rows.length === 0) return null;

  return (
    <div
      className="absolute top-2 right-2 pixel-panel flex flex-col gap-2 px-8 py-6"
      style={{ width: 220, zIndex: 50, pointerEvents: 'none' }}
    >
      <span className="text-2xs" style={{ opacity: 0.6, letterSpacing: '0.08em' }}>
        作業ログ
      </span>
      {rows.map((r) => (
        <div key={r.id} className="flex flex-col gap-0 overflow-hidden">
          <div className="flex items-center gap-3">
            <span
              className="w-5 h-5 rounded-full shrink-0"
              style={{
                background: r.color || NOBORDER_AGENT_LABEL_FALLBACK_COLOR,
                opacity: r.isIdle ? 0.35 : 1,
                boxShadow: r.isIdle
                  ? 'none'
                  : `0 0 4px ${r.color || NOBORDER_AGENT_LABEL_FALLBACK_COLOR}`,
              }}
            />
            <span
              className="leading-none"
              style={{ fontSize: '15px', fontWeight: 'bold', color: r.color || undefined }}
            >
              {r.name}
            </span>
          </div>
          <span
            className="text-2xs leading-tight overflow-hidden text-ellipsis block"
            style={{ opacity: r.isIdle ? 0.5 : 0.95, marginLeft: 13 }}
          >
            {r.activity}
          </span>
        </div>
      ))}
    </div>
  );
}
