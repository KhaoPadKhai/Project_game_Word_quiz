from fastapi import APIRouter, HTTPException,status
from app.api.deps import SessionDep, Current_userDep, CurrentSuperuserDep
from app import crud_stage
from app.schemas.schema_stage import StagePublic, StageCreate,StageUpdate

from app.schemas.schema_token import Message
import uuid


router = APIRouter(
    tags=["Stages"]
)

@router.get("/stages", response_model=list[StagePublic])
def Player_get_Stages(session: SessionDep, _: Current_userDep) -> list[StagePublic] | None:
   
    stages = crud_stage.get_stages(session, published_only= True)
     
    return stages



# admin stages
@router.post("/admin/stages", response_model=StagePublic, status_code=status.HTTP_201_CREATED)
def check_order_stages(session: SessionDep, _:CurrentSuperuserDep, stage_in: StageCreate ): #stage มี order_index อยู่แล้ว
  
    real_index = crud_stage.get_stage_by_order(session, stage_in.order_index)
    if real_index:
        raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail= "stages duplicaes"
        )
    stages = crud_stage.create_stage(session, stage_in)
    return stages
    


@router.get("/admin/stages", response_model=list[StagePublic])
def get_by_stages_all(session:SessionDep, _:CurrentSuperuserDep):
  
    statement = crud_stage.get_stages(session, published_only=False)
    return statement

@router.patch("/admin/stages/{stage_id}", response_model=StagePublic)
def get_stage_id(session: SessionDep, _:CurrentSuperuserDep,stage_id:uuid.UUID, stage_updete:StageUpdate):
  
    stage = crud_stage.get_stage_by_id(session,stage_id)
    if not stage:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND
        )
    if stage_updete.order_index is not None and stage_updete.order_index != stage.order_index:
        crud_stage.get_stage_by_order(session,stage_updete.order_index)
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST
        )
    if stage_updete.is_published is True:
        if len(crud_stage.get_words_by_stage(session,stage_id)) != 15:
           raise HTTPException(
                       status_code=status.HTTP_400_BAD_REQUEST1
                   )
    return crud_stage.update_stage(session, stage, stage_updete)

@router.delete("/admin/stages/{stage_id}",response_model=Message)
def delete_stage(session:SessionDep, stage_id: uuid.UUID, _:CurrentSuperuserDep):

    stage_delete = crud_stage.get_stage_by_id(session, stage_id)
    if not stage_delete:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND
        )
    crud_stage.delete_stage(session,stage_delete)
    return Message(message="Stage deleted successfully")

