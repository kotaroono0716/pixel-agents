import {
  TYPE_FRAME_DURATION_SEC,
  WALK_FRAME_DURATION_SEC,
  WALK_SPEED_PX_PER_SEC,
  WANDER_MOVES_BEFORE_REST_MAX,
  WANDER_MOVES_BEFORE_REST_MIN,
} from '../../constants.js';
import { findPath } from '../layout/tileMap.js';
import type { CharacterSprites } from '../sprites/spriteData.js';
import { isReadingToolName } from '../toolUtils.js';
import type { Character, Seat, SpriteData, TileType as TileTypeVal } from '../types.js';
import { CharacterState, Direction, TILE_SIZE } from '../types.js';

/** Whether a tool should show the reading animation (vs typing). Taxonomy comes
 *  from the active HookProvider via the `providerCapabilities` message. */
export function isReadingTool(tool: string | null): boolean {
  if (!tool) return false;
  return isReadingToolName(tool);
}

/** Pixel center of a tile */
function tileCenter(col: number, row: number): { x: number; y: number } {
  return {
    x: col * TILE_SIZE + TILE_SIZE / 2,
    y: row * TILE_SIZE + TILE_SIZE / 2,
  };
}

/** Direction from one tile to an adjacent tile */
function directionBetween(
  fromCol: number,
  fromRow: number,
  toCol: number,
  toRow: number,
): Direction {
  const dc = toCol - fromCol;
  const dr = toRow - fromRow;
  if (dc > 0) return Direction.RIGHT;
  if (dc < 0) return Direction.LEFT;
  if (dr > 0) return Direction.DOWN;
  return Direction.UP;
}

export function createCharacter(
  id: number,
  palette: number,
  seatId: string | null,
  seat: Seat | null,
  hueShift = 0,
): Character {
  const col = seat ? seat.seatCol : 1;
  const row = seat ? seat.seatRow : 1;
  const center = tileCenter(col, row);
  return {
    id,
    state: CharacterState.TYPE,
    dir: seat ? seat.facingDir : Direction.DOWN,
    x: center.x,
    y: center.y,
    tileCol: col,
    tileRow: row,
    path: [],
    moveProgress: 0,
    currentTool: null,
    palette,
    hueShift,
    frame: 0,
    frameTimer: 0,
    wanderTimer: 0,
    wanderCount: 0,
    wanderLimit: randomInt(WANDER_MOVES_BEFORE_REST_MIN, WANDER_MOVES_BEFORE_REST_MAX),
    isActive: true,
    seatId,
    restSeatId: null,
    bubbleType: null,
    bubbleTimer: 0,
    seatTimer: 0,
    isSubagent: false,
    parentAgentId: null,
    matrixEffect: null,
    matrixEffectTimer: 0,
    matrixEffectSeeds: [],
    inputTokens: 0,
    outputTokens: 0,
  };
}

export function updateCharacter(
  ch: Character,
  dt: number,
  walkableTiles: Array<{ col: number; row: number }>,
  seats: Map<string, Seat>,
  tileMap: TileTypeVal[][],
  blockedTiles: Set<string>,
): void {
  ch.frameTimer += dt;

  // NoBorder: decide where this character should be right now.
  // Active → work seat (desk). Idle → rest seat (sofa); fall back to the work
  // seat when no rest seat is assigned. `walkableTiles` is kept for signature
  // compatibility (wandering was removed in favour of fixed work/rest seats).
  void walkableTiles;
  const targetSeatId = ch.isActive ? ch.seatId : (ch.restSeatId ?? ch.seatId);
  const targetSeat = targetSeatId ? (seats.get(targetSeatId) ?? null) : null;
  const atTarget =
    !!targetSeat && ch.tileCol === targetSeat.seatCol && ch.tileRow === targetSeat.seatRow;

  const walkTo = (seat: Seat): boolean => {
    const path = findPath(
      ch.tileCol,
      ch.tileRow,
      seat.seatCol,
      seat.seatRow,
      tileMap,
      blockedTiles,
    );
    if (path.length > 0) {
      ch.path = path;
      ch.moveProgress = 0;
      ch.state = CharacterState.WALK;
      ch.frame = 0;
      ch.frameTimer = 0;
      return true;
    }
    return false;
  };

  const sit = (seat: Seat): void => {
    ch.state = CharacterState.TYPE;
    ch.dir = seat.facingDir;
    ch.frame = 0;
    ch.frameTimer = 0;
  };

  switch (ch.state) {
    case CharacterState.TYPE: {
      if (ch.frameTimer >= TYPE_FRAME_DURATION_SEC) {
        ch.frameTimer -= TYPE_FRAME_DURATION_SEC;
        ch.frame = (ch.frame + 1) % 2;
      }
      // No seat at all (e.g. sub-agent) — keep typing in place.
      if (!targetSeat) break;
      // Already where we belong — just keep facing the right way.
      if (atTarget) {
        ch.dir = targetSeat.facingDir;
        break;
      }
      // Wrong place: activity flipped (active⇄idle). Brief linger, then move.
      if (ch.seatTimer > 0) {
        ch.seatTimer -= dt;
        break;
      }
      ch.seatTimer = 0; // clear sentinel (-1 = "go now")
      if (!walkTo(targetSeat)) sit(targetSeat);
      break;
    }

    case CharacterState.IDLE: {
      // Static pose while standing.
      ch.frame = 0;
      if (ch.seatTimer < 0) ch.seatTimer = 0; // clear turn-end sentinel
      if (!targetSeat) break; // no seat — stand in place
      if (atTarget) {
        sit(targetSeat);
      } else {
        walkTo(targetSeat);
      }
      break;
    }

    case CharacterState.WALK: {
      // Walk animation
      if (ch.frameTimer >= WALK_FRAME_DURATION_SEC) {
        ch.frameTimer -= WALK_FRAME_DURATION_SEC;
        ch.frame = (ch.frame + 1) % 4;
      }

      if (ch.path.length === 0) {
        // Path complete — snap to tile center and decide what to do.
        const center = tileCenter(ch.tileCol, ch.tileRow);
        ch.x = center.x;
        ch.y = center.y;

        if (targetSeat && ch.tileCol === targetSeat.seatCol && ch.tileRow === targetSeat.seatRow) {
          // Arrived at the seat we wanted — sit down.
          sit(targetSeat);
        } else if (!targetSeat) {
          ch.state = ch.isActive ? CharacterState.TYPE : CharacterState.IDLE;
          ch.frame = 0;
          ch.frameTimer = 0;
        } else {
          // Not at the (possibly changed) target — let IDLE repath next tick.
          ch.state = CharacterState.IDLE;
          ch.frame = 0;
          ch.frameTimer = 0;
        }
        break;
      }

      // Move toward next tile in path
      const nextTile = ch.path[0];
      ch.dir = directionBetween(ch.tileCol, ch.tileRow, nextTile.col, nextTile.row);

      ch.moveProgress += (WALK_SPEED_PX_PER_SEC / TILE_SIZE) * dt;

      const fromCenter = tileCenter(ch.tileCol, ch.tileRow);
      const toCenter = tileCenter(nextTile.col, nextTile.row);
      const t = Math.min(ch.moveProgress, 1);
      ch.x = fromCenter.x + (toCenter.x - fromCenter.x) * t;
      ch.y = fromCenter.y + (toCenter.y - fromCenter.y) * t;

      if (ch.moveProgress >= 1) {
        // Arrived at next tile
        ch.tileCol = nextTile.col;
        ch.tileRow = nextTile.row;
        ch.x = toCenter.x;
        ch.y = toCenter.y;
        ch.path.shift();
        ch.moveProgress = 0;
      }

      // If the target changed mid-walk (active⇄idle), repath to the new seat.
      if (targetSeat) {
        const lastStep = ch.path[ch.path.length - 1];
        if (
          !lastStep ||
          lastStep.col !== targetSeat.seatCol ||
          lastStep.row !== targetSeat.seatRow
        ) {
          const newPath = findPath(
            ch.tileCol,
            ch.tileRow,
            targetSeat.seatCol,
            targetSeat.seatRow,
            tileMap,
            blockedTiles,
          );
          if (newPath.length > 0) {
            ch.path = newPath;
            ch.moveProgress = 0;
          }
        }
      }
      break;
    }
  }
}

/** Get the correct sprite frame for a character's current state and direction */
export function getCharacterSprite(ch: Character, sprites: CharacterSprites): SpriteData {
  switch (ch.state) {
    case CharacterState.TYPE:
      if (isReadingTool(ch.currentTool)) {
        return sprites.reading[ch.dir][ch.frame % 2];
      }
      return sprites.typing[ch.dir][ch.frame % 2];
    case CharacterState.WALK:
      return sprites.walk[ch.dir][ch.frame % 4];
    case CharacterState.IDLE:
      return sprites.walk[ch.dir][1];
    default:
      return sprites.walk[ch.dir][1];
  }
}

function randomInt(min: number, max: number): number {
  return min + Math.floor(Math.random() * (max - min + 1));
}
