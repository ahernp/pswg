# Mojibake

Problems with encoding are called mojibake (文字化け): "unintelligible sequence of characters".

<table class="non-datatable">
<thead>
<tr>
<th>Type</th>
<th>Example</th>
</tr>
</thead>
<tbody>
<tr>
<td>NOT mojibake</td>
<td>Minä tykkään Unicodesta!</td>
</tr>
<tr>
<td>UTF-8 shown as ISO-8859-1</td>
<td>MinÃ¤ tykkÃ¤Ã¤n Unicodesta!</td>
</tr>
<tr>
<td>ISO-8859-1 shown as UTF-8</td>
<td>Min� tykk��n Unicodesta!</td>
</tr>
</tbody>
</table>

* 8-bit encoding can encode/decode everything
* UTF-8 uses '�' in case of errors
* Can be caused by [smart apostrophes](https://cmosshoptalk.com/2019/03/19/smart-apostrophes-cmos-6-117/) from unsupported fonts: Right or close quotation mark used as apostrophe.
* ISO-8859-1 was the default character in HTML 4.01. The first part of ISO-8859-1 (entity numbers from 0-127) is the original ASCII character-set. It contains numbers, upper and lowercase English letters, and some special characters.