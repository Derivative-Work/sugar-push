// The camcorder's voice: a 5x7 dot-matrix face drawn here (no font file), each lit cell a square on whole pixels with
// a hard black outline, like a camcorder's on-screen display. Only the glyphs the kit needs.
import React from 'react';

const G: Record<string, string[]> = {
  '0': ['.###.', '#...#', '#...#', '#...#', '#...#', '#...#', '.###.'],
  '1': ['..#..', '.##..', '..#..', '..#..', '..#..', '..#..', '.###.'],
  '2': ['.###.', '#...#', '....#', '...#.', '..#..', '.#...', '#####'],
  '3': ['#####', '...#.', '..#..', '...#.', '....#', '#...#', '.###.'],
  '4': ['...#.', '..##.', '.#.#.', '#..#.', '#####', '...#.', '...#.'],
  '5': ['#####', '#....', '####.', '....#', '....#', '#...#', '.###.'],
  '6': ['..##.', '.#...', '#....', '####.', '#...#', '#...#', '.###.'],
  '7': ['#####', '....#', '...#.', '..#..', '.#...', '.#...', '.#...'],
  '8': ['.###.', '#...#', '#...#', '.###.', '#...#', '#...#', '.###.'],
  '9': ['.###.', '#...#', '#...#', '.####', '....#', '...#.', '.##..'],
  R: ['####.', '#...#', '#...#', '####.', '#.#..', '#..#.', '#...#'],
  E: ['#####', '#....', '#....', '####.', '#....', '#....', '#####'],
  C: ['.###.', '#...#', '#....', '#....', '#....', '#...#', '.###.'],
  ' ': ['.....', '.....', '.....', '.....', '.....', '.....', '.....'],
};

/** Width in pixels of a string at cell size u (5 cells per glyph, 1 cell between glyphs). */
export const pixelWidth = (s: string, u: number) => (s.length * 6 - 1) * u;
export const pixelHeight = (u: number) => 7 * u;

/** A line of dot-matrix text with its top-left at (x, y), cells of u px, an outline of o px. */
export const PixelText: React.FC<{text: string; x: number; y: number; u: number; o?: number; color?: string; outline?: string}> = ({
  text, x, y, u, o = 2, color = '#f4f4ef', outline = 'rgba(0,0,0,0.92)',
}) => {
  const cells: [number, number][] = [];
  [...text].forEach((ch, i) => (G[ch] ?? G[' ']).forEach((row, r) => [...row].forEach((c, k) => {
    if (c === '#') cells.push([x + (i * 6 + k) * u, y + r * u]);
  })));
  return (
    <g shapeRendering="crispEdges">
      {cells.map(([cx, cy], i) => <rect key={`o${i}`} x={cx - o} y={cy - o} width={u + 2 * o} height={u + 2 * o} fill={outline} />)}
      {cells.map(([cx, cy], i) => <rect key={`c${i}`} x={cx} y={cy} width={u} height={u} fill={color} />)}
    </g>
  );
};
