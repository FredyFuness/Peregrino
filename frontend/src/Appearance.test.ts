import {describe,it,expect} from 'vitest';
import {liturgicalStyle} from './Appearance';
describe('liturgical appearance',()=>{it.each([[11,3,'purple'],[11,13,'rose'],[11,25,'white'],[4,24,'red'],[4,25,'green'],[2,29,'red'],[3,3,'red']] as const)('selects color for 2026 month %i day %i',(m,d,color)=>expect(liturgicalStyle(new Date(2026,m,d)).color).toBe(color));});
