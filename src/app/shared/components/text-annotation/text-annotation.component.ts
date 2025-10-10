import { Component, Input } from '@angular/core';
//import { data } from './datafile';
@Component({
  selector: 'app-text-annotation',
  templateUrl: './text-annotation.component.html',
  styleUrls: ['./text-annotation.component.scss'],
  standalone: false,
})
export class TextAnnotationComponent {
  @Input() value: any;
  annotatedTexts: any[] = [];
  colorsArray = ['purple', 'orange', 'red', 'green', 'blue', 'brown'];
  entityColorMap: { [key: string]: any } = {};

  constructor() {
    //this.annotatedText = this.getAnnotatedText(data.original_text, data.entities);
  }
  ngOnChanges() {
    this.value.forEach((item: any) => {
      const annotatedText = this.getAnnotatedText(item.original_text, item.entities);
      this.annotatedTexts.push(annotatedText);
    });
  }
  getAnnotatedText(originalText: string, entities: any[]): any[] {
    let annotatedText: any[] = [];
    let currentIndex = 0;
    let colorIndex = 0;
    entities.sort((a, b) => a.entity_start - b.entity_start);

    for (const entity of entities) {
      const { entity_start, entity_end, entity_type, entity_value } = entity;

      //Assign a color to the entity type if it's not already assigned
      if (!this.entityColorMap[entity_type]) {
        this.entityColorMap[entity_type] = this.colorsArray[colorIndex];
        colorIndex = (colorIndex + 1) % this.colorsArray.length;
      }

      // Add the non-annotated text segment
      if (currentIndex < entity_start) {
        const nonAnnotatedText = originalText.substring(currentIndex, entity_start);
        annotatedText.push({ text: nonAnnotatedText, entity_type: null });
        currentIndex = entity_start;
      }

      // Add the annotated entity value and type
      const annotatedEntity = {
        text: entity_value,
        entity_type: entity_type,
      };
      annotatedText.push(annotatedEntity);
      // Update the current index
      currentIndex = entity_end + 1;
    }

    // Add the remaining non-annotated text segment
    if (currentIndex < originalText.length) {
      const nonAnnotatedText = originalText.substring(currentIndex);
      annotatedText.push({ text: nonAnnotatedText, entity_type: null });
    }
    console.log(annotatedText);
    return annotatedText;
  }
}
