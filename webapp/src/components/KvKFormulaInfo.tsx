import { Trophy } from 'lucide-react';
import { getKvKConfig } from '../config/kvkPoints';

export default function KvKFormulaInfo() {
  const config = getKvKConfig();

  if (!config.enabled) {
    return null;
  }

  return (
    <div className="collapse collapse-arrow bg-base-200 shadow-lg border border-base-300">
      <input type="checkbox" />
      <div className="collapse-title font-bold flex items-center gap-2">
        <Trophy className="w-5 h-5 text-warning" />
        KvK Points Formula
      </div>
      <div className="collapse-content">
        <div className="font-mono bg-base-100 p-4 rounded-lg border border-base-300 mt-2">
          <div className="text-base">
            KvK Points = (T4 Kills Gained × <span className="text-warning font-bold">{config.t4Weight}</span>) +
            (T5 Kills Gained × <span className="text-success font-bold">{config.t5Weight}</span>) +
            (Deaths Gained × <span className="text-info font-bold">{config.deathWeight}</span>)
          </div>
          <div className="text-sm text-base-content/60 mt-2">
            Note: Calculated from gains between selected scans (war performance)
          </div>
        </div>
      </div>
    </div>
  );
}
