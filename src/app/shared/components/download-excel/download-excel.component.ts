import { Component, Input, OnInit } from '@angular/core';
import { Item, RequestItem } from '../../types/view.types';
import * as XLSX from 'xlsx';
import { FileSaverService } from 'ngx-filesaver';
@Component({
  selector: 'app-download-excel',
  templateUrl: './download-excel.component.html',
  styleUrls: ['./download-excel.component.scss'],
  standalone: false,
})
export class DownloadExcelComponent implements OnInit {
  @Input() item!: any; // Changed to any to handle both Item and array
  @Input() id!: number | RequestItem[];
  @Input() excel_order: any;
  @Input() disabled = false;
  constructor(private _FileSaverService: FileSaverService) {}

  ngOnInit() {
    console.log(this.item);
  }
  downloadFile(data?: any) {
    // Use this.item if no data is provided (this.item should be the array of selected items)
    const downloadData = data || this.item;

    if (!downloadData || !Array.isArray(downloadData) || downloadData.length === 0) {
      console.error('No data available for download');
      return;
    }

    console.log('INITIAL', downloadData);

    let processedData = downloadData;

    if (this.excel_order && Array.isArray(this.excel_order)) {
      processedData = downloadData.map((item: any) => {
        let temp: any = {};
        this.excel_order.forEach((key: any) => {
          temp[key] = item?.[key] || '';
        });
        return temp;
      });
    }

    console.log('FINAL', processedData);

    const worksheet: XLSX.WorkSheet = XLSX.utils.json_to_sheet(processedData);
    const workbook: XLSX.WorkBook = { Sheets: { Sheet1: worksheet }, SheetNames: ['Sheet1'] };
    const excelBuffer: Blob = XLSX.write(workbook, { bookType: 'xlsx', type: 'array' });
    const filename = this.id ? `${this.id}.xlsx` : 'download.xlsx';
    this._FileSaverService.save(
      new Blob([excelBuffer], { type: 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet' }),
      filename
    );
  }
}
