import csv
import io
import uuid
from datetime import date

from fastapi import APIRouter, Depends
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.deps import get_current_user
from app.db.session import get_db
from app.models.enums import OrderStatus
from app.repositories.order_repository import OrderRepository

router = APIRouter()

EXPORT_ROW_CAP = 10_000


@router.get("/export")
async def export_report(
    region_id: uuid.UUID | None = None,
    customer_id: uuid.UUID | None = None,
    status: OrderStatus | None = None,
    date_from: date | None = None,
    date_to: date | None = None,
    db: AsyncSession = Depends(get_db),
    _user=Depends(get_current_user),
) -> StreamingResponse:
    repo = OrderRepository(db)
    items, _total = await repo.list_filtered(
        offset=0,
        limit=EXPORT_ROW_CAP,
        region_id=region_id,
        customer_id=customer_id,
        status=status,
        date_from=date_from,
        date_to=date_to,
    )

    buffer = io.StringIO()
    writer = csv.writer(buffer)
    writer.writerow(
        ["order_number", "customer_name", "region_name", "order_date", "status", "total_amount"]
    )
    for row in items:
        writer.writerow(
            [
                row["order_number"],
                row["customer_name"],
                row["region_name"],
                row["order_date"],
                row["status"].value if hasattr(row["status"], "value") else row["status"],
                row["total_amount"],
            ]
        )
    buffer.seek(0)

    filename = f"sales-report-{date.today().isoformat()}.csv"
    return StreamingResponse(
        iter([buffer.getvalue()]),
        media_type="text/csv",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )
