# Partition manager

MBR parsing checks the signature, empty/malformed entry shape, device bounds and overlaps. Protective MBRs select GPT parsing. GPT parsing validates signature, header size/CRC, entry count/size limits, entry-table bounds/CRC, usable-LBA ranges and partition overlaps. Backup GPT header recovery and disk repair are intentionally absent.
