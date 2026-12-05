import { describe,it,expect } from 'vitest';
import { season,advent,easter,mysteryIndex } from './Spiritual';
import { novenaDay } from './Devotions';
const d=(y:number,m:number,n:number)=>new Date(y,m-1,n);
describe('Catholic calendar',()=>{
it('starts Advent on correct Sundays',()=>{expect(advent(2026)).toEqual(d(2026,11,29));expect(advent(2027)).toEqual(d(2027,11,28));});
it('calculates Easter',()=>{expect(easter(2026)).toEqual(d(2026,4,5));expect(easter(2027)).toEqual(d(2027,3,28));});
it.each([[2026,12,3,'Adviento'],[2026,12,25,'Navidad'],[2026,2,18,'Cuaresma'],[2026,3,29,'Semana Santa'],[2026,4,5,'Pascua'],[2026,5,24,'Pascua'],[2026,5,25,'Tiempo Ordinario']] as const)('classifies %i-%i-%i',(y,m,n,s)=>expect(season(d(y,m,n))).toBe(s));
it('assigns all seven rosary days',()=>expect(Array.from({length:7},(_,i)=>mysteryIndex(d(2026,11,29+i)))).toEqual([2,0,1,2,3,1,0]));
it('limits novena to December 16–24',()=>{expect(novenaDay(d(2026,12,15))).toBeNull();expect(novenaDay(d(2026,12,16))).toBe(1);expect(novenaDay(d(2026,12,24))).toBe(9);expect(novenaDay(d(2026,12,25))).toBeNull();});
});
