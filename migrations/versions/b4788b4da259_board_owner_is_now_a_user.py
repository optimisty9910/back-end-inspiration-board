"""board owner is now a user

Revision ID: b4788b4da259
Revises: e0fd9bc25d4e
Create Date: 2026-12-21 17:10:08.918101

"""
from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision = 'b4788b4da259'
down_revision = 'e0fd9bc25d4e'
branch_labels = None
depends_on = None


def upgrade():
    with op.batch_alter_table('board', schema=None) as batch_op:
        batch_op.add_column(sa.Column('user_id', sa.Integer(), nullable=True))

    # Old boards only have an owner name, so give each name a placeholder user
    # (username = the old name) and link the boards to it.
    op.execute("""
        INSERT INTO "user" (email, username)
        SELECT DISTINCT md5(owner) || '@old-boards.local', owner FROM board
        ON CONFLICT (email) DO NOTHING
    """)
    op.execute("""
        UPDATE board SET user_id = "user".id
        FROM "user"
        WHERE "user".email = md5(board.owner) || '@old-boards.local'
    """)

    with op.batch_alter_table('board', schema=None) as batch_op:
        batch_op.alter_column('user_id', nullable=False)
        batch_op.create_foreign_key('fk_board_user_id_user', 'user', ['user_id'], ['id'])
        batch_op.drop_column('owner')


def downgrade():
    with op.batch_alter_table('board', schema=None) as batch_op:
        batch_op.add_column(sa.Column('owner', sa.VARCHAR(), autoincrement=False, nullable=True))

    # Put the owner name back from the board's user.
    op.execute("""
        UPDATE board SET owner = "user".username
        FROM "user"
        WHERE "user".id = board.user_id
    """)

    with op.batch_alter_table('board', schema=None) as batch_op:
        batch_op.alter_column('owner', nullable=False)
        batch_op.drop_constraint('fk_board_user_id_user', type_='foreignkey')
        batch_op.drop_column('user_id')
