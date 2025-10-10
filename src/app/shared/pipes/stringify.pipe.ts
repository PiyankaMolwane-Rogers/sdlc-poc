import { Pipe, PipeTransform } from '@angular/core';

@Pipe({
  name: 'stringify',
  standalone: false,
})
export class StringifyPipe implements PipeTransform {
  transform(value: any): string {
    if (typeof value === 'string') return value;
    return value !== null && value !== undefined ? value.toString() : '';
  }
}
