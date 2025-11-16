# Bangladesh Postcode Reference

This application is configured for Bangladesh postcodes (4-digit format).

## Common Bangladesh Postcodes

### Dhaka Division
| Area | Postcode | Description |
|------|----------|-------------|
| Dhanmondi | 1205, 1209 | Residential area with many gyms |
| Gulshan | 1212, 1213 | Upscale area with fitness centers |
| Banani | 1213 | Commercial area |
| Mirpur | 1216 | Large residential area |
| Uttara | 1230 | Modern residential area |
| Mohammadpur | 1207 | Residential area |
| Motijheel | 1000 | Commercial center |
| Tejgaon | 1215 | Industrial/commercial area |

### Chittagong Division
| Area | Postcode | Description |
|------|----------|-------------|
| Chittagong City | 4000 | Main city area |
| Agrabad | 4100 | Commercial area |
| Patenga | 4200 | Coastal area |

### Sylhet Division
| Area | Postcode | Description |
|------|----------|-------------|
| Sylhet City | 3100 | Main city area |
| Zindabazar | 3100 | Commercial area |

### Rajshahi Division
| Area | Postcode | Description |
|------|----------|-------------|
| Rajshahi City | 6000 | Main city area |

### Khulna Division
| Area | Postcode | Description |
|------|----------|-------------|
| Khulna City | 9000 | Main city area |

### Barisal Division
| Area | Postcode | Description |
|------|----------|-------------|
| Barisal City | 8200 | Main city area |

### Rangpur Division
| Area | Postcode | Description |
|------|----------|-------------|
| Rangpur City | 5400 | Main city area |

### Mymensingh Division
| Area | Postcode | Description |
|------|----------|-------------|
| Mymensingh City | 2200 | Main city area |

## Usage Examples

### Search for gyms in Dhaka (Dhanmondi):
```bash
python main.py -p "1209"
```

### Search for gyms in Dhaka (Gulshan):
```bash
python main.py -p "1212"
```

### Search for gyms in Dhaka (Mirpur):
```bash
python main.py -p "1216"
```

### Search for gyms in Chittagong:
```bash
python main.py -p "4000"
```

### Search for gyms in Sylhet:
```bash
python main.py -p "3100"
```

## Postcode Format

- **Format:** Exactly 4 digits
- **Valid Examples:** 1215, 4000, 3100, 6000
- **Invalid Examples:** 12, 12345, SW1A, ABC123

## Tips

1. **Urban Areas:** Major cities like Dhaka (1200-1230), Chittagong (4000-4200) typically have more gyms
2. **Specific Areas:** Use specific area postcodes for better results (e.g., 1212 for Gulshan instead of general Dhaka codes)
3. **Multiple Searches:** Try different postcodes in the same city to find all gyms in different areas

## Need Help?

If you're unsure about a postcode:
1. Check the Bangladesh Post Office website
2. Use Google Maps to find the postcode for a specific area
3. Try major city postcodes first (Dhaka: 1215, Chittagong: 4000, Sylhet: 3100)
