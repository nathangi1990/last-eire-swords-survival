const rewards={jed:{materials:1},niall:{electricity:2},john:{medicine:1},joe:{food:2},eoin:{ammunition:1}};
export function specialistBenefits(story){const result={};for(const [id,reward] of Object.entries(rewards)){const q=story[id];if(q?.stage!=='complete'||(q.requests||0)<3)continue;for(const [k,v] of Object.entries(reward))result[k]=(result[k]||0)+v}return result}
