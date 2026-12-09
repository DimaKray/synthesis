// Ферма досвіду в Енді (DeD_WateIT): у радіусі R блоків від центру природно спавняться
// лише ендермени (і ендерміти). Яйця, спавнери, команди тощо не чіпаємо.
const XP_FARM = { dim: 'minecraft:the_end', x: 231, z: -52, r: 128 };
const XP_FARM_ALLOWED = ['minecraft:enderman', 'minecraft:endermite'];
const XP_FARM_BLOCKED_TYPES = ['NATURAL', 'CHUNK_GENERATION', 'PATROL', 'EVENT', 'REINFORCEMENT'];

EntityEvents.checkSpawn(event => {
  if (String(event.level.dimension) !== XP_FARM.dim) return;
  const dx = event.x - XP_FARM.x, dz = event.z - XP_FARM.z;
  if (dx * dx + dz * dz > XP_FARM.r * XP_FARM.r) return;
  if (XP_FARM_BLOCKED_TYPES.indexOf(String(event.type)) < 0) return;
  if (XP_FARM_ALLOWED.indexOf(String(event.entity.type)) >= 0) return;
  event.cancel();
});
